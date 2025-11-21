import os
import json
import re
from pathlib import Path
from src.utils.llm_client import LLMClient

INPUT_TEXT_PATH = Path(__file__).parent.parent / 'data' / 'output' / 'uk_act_2025_clean_text.txt'
OUTPUT_JSON_PATH = Path(__file__).parent.parent / 'data' / 'output' / 'legislative_analysis.json'

CHUNK_SIZE = 3000  # Safe chunk size to avoid Gemini token limit issues

CATEGORIES = {
    "definitions": "Extract the definitions section including key terms such as LCWRA, Standard Allowance and related definitions.",
    "obligations": "Extract obligations outlined in the Act, focusing on duties of the Secretary of State and claimants’ responsibilities.",
    "responsibilities": "Extract responsibilities of the administering authority as per the Act.",
    "eligibility": "Extract eligibility criteria including claimant requirements and any conditions for claiming Universal Credit.",
    "payments": "Extract payment-related information including standard allowance amounts and LCWRA elements.",
    "penalties": "Extract enforcement mechanisms and penalties for non-compliance.",
    "record_keeping": "Extract requirements related to record-keeping, reporting, and assessments under the Act."
}

def split_large_paragraph(para, max_size):
    """Split large paragraph into smaller chunks by sentences."""
    sentences = re.split(r'(?<=[.!?]) +', para)
    chunks = []
    current = ""
    for sent in sentences:
        if len(current) + len(sent) + 1 <= max_size:
            current += sent + " "
        else:
            chunks.append(current.strip())
            current = sent + " "
    if current:
        chunks.append(current.strip())
    return chunks

def chunk_text(text, max_size=CHUNK_SIZE):
    paragraphs = text.split('\n\n')
    chunks = []
    current_chunk = ""

    for para in paragraphs:
        para = para.strip()
        if len(para) > max_size:
            sub_chunks = split_large_paragraph(para, max_size)
            for sc in sub_chunks:
                if len(current_chunk) + len(sc) + 2 <= max_size:
                    current_chunk += sc + "\n\n"
                else:
                    chunks.append(current_chunk.strip())
                    current_chunk = sc + "\n\n"
        else:
            if len(current_chunk) + len(para) + 2 <= max_size:
                current_chunk += para + "\n\n"
            else:
                chunks.append(current_chunk.strip())
                current_chunk = para + "\n\n"
    if current_chunk:
        chunks.append(current_chunk.strip())
    return chunks

def create_prompt(category_desc, chunk_text):
    return (
        f"You are a legal expert. From the following excerpt of the Universal Credit Act 2025, "
        f"extract and summarize information specifically about: {category_desc}\n\n"
        f"Excerpt:\n{chunk_text}\n\n"
        "Please provide a detailed but concise summary relevant to the category."
    )

def analyze_category(llm_client, category, description, chunks):
    print(f"Analyzing category '{category}'...")
    aggregated_text = []

    for idx, chunk in enumerate(chunks, 1):
        prompt = create_prompt(description, chunk)
        print(f"Processing chunk {idx}/{len(chunks)} for {category}...")
        print(f"Prompt length: {len(prompt)} characters")

        response = llm_client.complete(prompt)
        aggregated_text.append(response.strip())

    combined = "\n\n".join(aggregated_text)
    return combined

def main():
    if not INPUT_TEXT_PATH.exists():
        print(f"Input text file not found: {INPUT_TEXT_PATH}")
        return

    with open(INPUT_TEXT_PATH, 'r', encoding='utf-8') as f:
        text = f.read()

    chunks = chunk_text(text)
    print(f"Text split into {len(chunks)} chunks for analysis.")

    llm_client = LLMClient()

    results = {}
    for category, description in CATEGORIES.items():
        content = analyze_category(llm_client, category, description, chunks)
        results[category] = content

    os.makedirs(OUTPUT_JSON_PATH.parent, exist_ok=True)
    with open(OUTPUT_JSON_PATH, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"\nLegislative analysis saved to {OUTPUT_JSON_PATH}")

    for category, content in results.items():
        print(f"\n--- {category.upper()} ---")
        print(content[:500].strip() + ('...' if len(content) > 500 else ''))

if __name__ == "__main__":
    main()
