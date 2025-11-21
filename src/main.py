import os
import json
from pathlib import Path

from src.pdf_extractor import extract_text_pdfplumber, extract_text_pypdf2, clean_text, save_text
from src.summarizer import chunk_text as summarizer_chunk_text, create_prompt as summarizer_create_prompt
from src.summarizer import deduplicate_bullets
from src.legislative_analyzer import chunk_text as legislative_chunk_text, create_prompt as legislative_create_prompt
from src.utils.llm_client import LLMClient

INPUT_PDF_PATH = Path(__file__).parent.parent / 'data' / 'input' / 'ukpga_20250022_en.pdf'
EXTRACTED_TEXT_PATH = Path(__file__).parent.parent / 'data' / 'output' / 'uk_act_2025_clean_text.txt'
SUMMARY_OUTPUT_PATH = Path(__file__).parent.parent / 'data' / 'output' / 'summary_bullet_points.txt'
LEGISLATIVE_OUTPUT_PATH = Path(__file__).parent.parent / 'data' / 'output' / 'legislative_analysis.json'
RULES_OUTPUT_PATH = Path(__file__).parent.parent / 'data' / 'output' / 'rule_check_results.json'
FINAL_REPORT_PATH = Path(__file__).parent.parent / 'data' / 'output' / 'final_report.json'


# Adapted RULES dict for rule checker import here if necessary
RULES = {
    "rule_1": "The Act must define key terms such as 'Universal Credit', 'Claimant', 'Standard Allowance', and 'LCWRA'.",
    "rule_2": "The Act must specify eligibility criteria for claimants.",
    "rule_3": "The Act must specify responsibilities of the administering authority.",
    "rule_4": "The Act must include enforcement mechanisms or penalties for non-compliance.",
    "rule_5": "The Act must include payment calculation or entitlement structure details.",
    "rule_6": "The Act must include record-keeping or reporting requirements."
}

def summarize_text(text, llm_client):
    chunks = summarizer_chunk_text(text)
    print(f"Summarizer: Text split into {len(chunks)} chunks.")
    all_bullets = []
    for idx, chunk in enumerate(chunks, 1):
        prompt = summarizer_create_prompt(chunk)
        print(f"Summarizer: Processing chunk {idx}/{len(chunks)}")
        response = llm_client.complete(prompt)
        lines = response.split('\n')
        bullets = [line.lstrip('-*• ').strip() for line in lines if line.strip()]
        all_bullets.extend(bullets)

    final_bullets = deduplicate_bullets(all_bullets)[:10]

    with open(SUMMARY_OUTPUT_PATH, 'w', encoding='utf-8') as f:
        for b in final_bullets:
            f.write(f"- {b}\n")
    print(f"Summarizer: Summary saved to {SUMMARY_OUTPUT_PATH}")
    return final_bullets

def analyze_legislative_sections(text, llm_client):
    chunks = legislative_chunk_text(text)
    print(f"Legislative Analyzer: Text split into {len(chunks)} chunks.")
    from src.legislative_analyzer import CATEGORIES  # Import categories dictionary
    results = {}

    for category, description in CATEGORIES.items():
        print(f"Legislative Analyzer: Analyzing category '{category}'")
        aggregated_text = []
        for idx, chunk in enumerate(chunks, 1):
            prompt = legislative_create_prompt(description, chunk)
            print(f"Legislative Analyzer: Processing chunk {idx}/{len(chunks)} for {category}")
            response = llm_client.complete(prompt)
            aggregated_text.append(response.strip())
        combined = "\n\n".join(aggregated_text)
        results[category] = combined

    with open(LEGISLATIVE_OUTPUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"Legislative Analyzer: Results saved to {LEGISLATIVE_OUTPUT_PATH}")
    return results

def check_rules(text, llm_client):
    from src.rule_checker import clean_llm_response  # Helper from rule_checker
    import json
    results = {}

    for rule_key, rule_desc in RULES.items():
        print(f"Rule Checker: Checking {rule_key}")
        prompt = (
            f"You are a legal compliance auditor. Given this Universal Credit Act excerpt:\n\n"
            f"{text[:8000]}\n\n"
            f"Does the Act comply with this rule: '{rule_desc}'? Reply YES or NO.\n"
            f"Provide confidence 0-100 and cite evidence.\n"
            f"Answer in JSON format like: {{\"compliance\":\"YES\",\"confidence\":90,\"evidence\":\"Text here\"}}"
        )
        response = llm_client.complete(prompt)
        try:
            cleaned_response = clean_llm_response(response)
            parsed = json.loads(cleaned_response)
            results[rule_key] = {
                "description": rule_desc,
                "compliance": parsed.get("compliance", "UNKNOWN"),
                "confidence": parsed.get("confidence", 0),
                "evidence": parsed.get("evidence", "None provided")
            }
        except Exception as e:
            print(f"Rule Checker: Failed to parse response for {rule_key}: {e}")
            results[rule_key] = {
                "description": rule_desc,
                "compliance": "ERROR",
                "confidence": 0,
                "evidence": f"Parsing failed. Raw: {response}"
            }

    with open(RULES_OUTPUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"Rule Checker: Results saved to {RULES_OUTPUT_PATH}")
    return results

def main():
    llm_client = LLMClient()
    try:
        print("Step 1: Extracting text from PDF...")
        text = extract_text_pdfplumber(INPUT_PDF_PATH)
        if not text:
            print("Primary extraction failed, trying fallback...")
            text = extract_text_pypdf2(INPUT_PDF_PATH)
        if not text:
            raise RuntimeError("PDF text extraction failed.")
        clean = clean_text(text)
        save_text(clean, EXTRACTED_TEXT_PATH)
        print(f"Step 1 completed: Clean text saved.")
    except Exception as e:
        print(f"Error in Step 1 (Extraction): {e}")
        return

    try:
        print("Step 2: Generating summary...")
        with open(EXTRACTED_TEXT_PATH, 'r', encoding='utf-8') as f:
            clean_text_data = f.read()
        summary_bullets = summarize_text(clean_text_data, llm_client)
        print("Step 2 completed.")
    except Exception as e:
        print(f"Error in Step 2 (Summarization): {e}")
        return

    try:
        print("Step 3: Analyzing legislative sections...")
        legislative_sections = analyze_legislative_sections(clean_text_data, llm_client)
        print("Step 3 completed.")
    except Exception as e:
        print(f"Error in Step 3 (Legislative analysis): {e}")
        return

    try:
        print("Step 4: Checking rule compliance...")
        rule_check_results = check_rules(clean_text_data, llm_client)
        print("Step 4 completed.")
    except Exception as e:
        print(f"Error in Step 4 (Rule checking): {e}")
        return

    try:
        print("Step 5: Combining results into final JSON...")
        final_report = {
            "document_info": {
                "title": "Universal Credit Act 2025",
                "source_pdf": str(INPUT_PDF_PATH.name)
            },
            "summary": summary_bullets,
            "legislative_sections": legislative_sections,
            "rule_compliance": rule_check_results
        }
        os.makedirs(FINAL_REPORT_PATH.parent, exist_ok=True)
        with open(FINAL_REPORT_PATH, 'w', encoding='utf-8') as f:
            json.dump(final_report, f, indent=2, ensure_ascii=False)
        print(f"Step 5 completed: Final report saved to {FINAL_REPORT_PATH}")
    except Exception as e:
        print(f"Error in Step 5 (Final report generation): {e}")
        return

if __name__ == "__main__":
    main()
