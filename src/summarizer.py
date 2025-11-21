import os
from pathlib import Path
from src.utils.llm_client import LLMClient
import textwrap

INPUT_TEXT_PATH = Path(__file__).parent.parent / 'data' / 'output' / 'uk_act_2025_clean_text.txt'
SUMMARY_OUTPUT_PATH = Path(__file__).parent.parent / 'data' / 'output' / 'summary_bullet_points.txt'

# Chunk size for prompt (Gemini tokens approx): ~1500 words (~10000 chars)
# Adjust this if needed depending on LLM token limits
CHUNK_SIZE = 10000

def chunk_text(text, max_size=CHUNK_SIZE):
    """Split text into chunks not exceeding max_size characters, splitting at paragraph ends."""
    paragraphs = text.split('\n\n')
    chunks = []
    current_chunk = ""
    for para in paragraphs:
        if len(current_chunk) + len(para) + 2 < max_size:
            current_chunk += para + '\n\n'
        else:
            chunks.append(current_chunk.strip())
            current_chunk = para + '\n\n'
    if current_chunk:
        chunks.append(current_chunk.strip())
    return chunks

def create_prompt(chunk_text: str) -> str:
    return (
        "You are an expert legal analyst. Based on the following excerpt from the Universal Credit Act 2025, "
        "generate 5 concise bullet points summarizing the key contents. Focus on:\n"
        " - Purpose of the Act\n"
        " - Key definitions (e.g., LCWRA, standard allowance)\n"
        " - Eligibility criteria\n"
        " - Obligations\n"
        " - Enforcement mechanisms\n\n"
        f"Excerpt:\n{chunk_text}\n\n"
        "Bullet Points:"
    )

def deduplicate_bullets(bullets):
    seen = set()
    unique_bullets = []
    for b in bullets:
        norm = b.lower().strip().rstrip('.')
        if norm not in seen:
            seen.add(norm)
            unique_bullets.append(b.strip())
    return unique_bullets

def main():
    if not INPUT_TEXT_PATH.exists():
        print(f"Input text file not found: {INPUT_TEXT_PATH}")
        return

    with open(INPUT_TEXT_PATH, 'r', encoding='utf-8') as f:
        text = f.read()

    chunks = chunk_text(text)
    print(f"Text split into {len(chunks)} chunks for processing.")

    llm_client = LLMClient()

    all_bullets = []
    for idx, chunk in enumerate(chunks, 1):
        prompt = create_prompt(chunk)
        print(f"Processing chunk {idx}...")
        response = llm_client.complete(prompt)
        
        # The response is expected as bullet points, possibly lines starting with -, *, etc.
        # Normalize response to list of bullets
        lines = response.split('\n')
        bullets = [line.lstrip('-*• ').strip() for line in lines if line.strip()]
        all_bullets.extend(bullets)

    # Deduplicate and limit to top 10 bullets
    final_bullets = deduplicate_bullets(all_bullets)[:10]

    # Save summary bullets to file
    os.makedirs(SUMMARY_OUTPUT_PATH.parent, exist_ok=True)
    with open(SUMMARY_OUTPUT_PATH, 'w', encoding='utf-8') as f:
        for bullet in final_bullets:
            f.write(f"- {bullet}\n")

    print("\nSummary bullet points generated:")
    for b in final_bullets:
        print(f"- {b}")

    print(f"\nSummary saved to {SUMMARY_OUTPUT_PATH}")

if __name__ == "__main__":
    main()
