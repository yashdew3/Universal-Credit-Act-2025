import os
import json
import re
from pathlib import Path
from src.utils.llm_client import LLMClient

INPUT_TEXT_PATH = Path(__file__).parent.parent / 'data' / 'output' / 'uk_act_2025_clean_text.txt'
OUTPUT_JSON_PATH = Path(__file__).parent.parent / 'data' / 'output' / 'rule_check_results.json'

RULES = {
    "rule_1": "The Act must define key terms such as 'Universal Credit', 'Claimant', 'Standard Allowance', and 'LCWRA'.",
    "rule_2": "The Act must specify eligibility criteria for claimants.",
    "rule_3": "The Act must specify responsibilities of the administering authority.",
    "rule_4": "The Act must include enforcement mechanisms or penalties for non-compliance.",
    "rule_5": "The Act must include payment calculation or entitlement structure details.",
    "rule_6": "The Act must include record-keeping or reporting requirements."
}

def clean_llm_response(response_text):
    """
    Remove markdown code block markers such as `````` from LLM response.
    """
    cleaned = re.sub(r"^```json\s*", "", response_text)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()

def create_prompt(rule_desc, act_text):
    return (
        f"You are a legal compliance auditor. Given the following excerpt from the Universal Credit Act 2025:\n\n"
        f"{act_text}\n\n"
        f"Answer the following:\n"
        f"1. Does the Act comply with this rule: '{rule_desc}'? Reply YES or NO.\n"
        f"2. Provide a confidence score (0-100) indicating how certain you are.\n"
        f"3. Cite specific text or section as evidence supporting your response.\n\n"
        f"Please provide your answer in JSON format like:\n"
        f"{{\"compliance\":\"YES\", \"confidence\": 90, \"evidence\": \"Text or Section here\"}}"
    )

def main():
    if not INPUT_TEXT_PATH.exists():
        print(f"Input text file not found: {INPUT_TEXT_PATH}")
        return

    with open(INPUT_TEXT_PATH, 'r', encoding='utf-8') as f:
        text = f.read()

    llm_client = LLMClient()

    results = {}

    for rule_key, rule_desc in RULES.items():
        print(f"Checking {rule_key}: {rule_desc}")

        prompt = create_prompt(rule_desc, text[:8000])  # limit to ~8k chars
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
            print(f"Failed to parse LLM response for {rule_key}: {e}")
            results[rule_key] = {
                "description": rule_desc,
                "compliance": "ERROR",
                "confidence": 0,
                "evidence": f"Parsing failed. Raw response: {response}"
            }

    os.makedirs(OUTPUT_JSON_PATH.parent, exist_ok=True)
    with open(OUTPUT_JSON_PATH, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"Rule compliance results saved to {OUTPUT_JSON_PATH}")

    for key, val in results.items():
        print(f"\n{key.upper()}: Compliance: {val['compliance']}, Confidence: {val['confidence']}")
        print(f"Evidence: {val['evidence'][:300]}{'...' if len(val['evidence']) > 300 else ''}")

if __name__ == "__main__":
    main()
