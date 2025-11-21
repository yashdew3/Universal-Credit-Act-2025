import json
from pathlib import Path
from datetime import datetime

SUMMARY_PATH = Path(__file__).parent.parent / 'data' / 'output' / 'summary_bullet_points.txt'
LEGISLATIVE_PATH = Path(__file__).parent.parent / 'data' / 'output' / 'legislative_analysis.json'
RULES_PATH = Path(__file__).parent.parent / 'data' / 'output' / 'rule_check_results.json'
FINAL_REPORT_PATH = Path(__file__).parent.parent / 'data' / 'output' / 'main_report.json'

def load_summary():
    with open(SUMMARY_PATH, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    # Clean bullets and remove empty lines
    summary = [line.strip("- \n") for line in lines if line.strip()]
    return summary

def load_json(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def validate_report(report):
    # Basic validation for required keys and types
    required_keys = ["document_info", "summary", "legislative_sections", "rule_compliance"]
    for key in required_keys:
        if key not in report:
            raise ValueError(f"Missing required key: {key}")

    if not isinstance(report["summary"], list):
        raise ValueError("Summary must be a list")

    if not isinstance(report["legislative_sections"], dict):
        raise ValueError("Legislative sections must be a dict")

    if not isinstance(report["rule_compliance"], list):
        raise ValueError("Rule compliance must be a list")

def main():
    summary = load_summary()
    legislative_sections = load_json(LEGISLATIVE_PATH)
    rule_compliance_dict = load_json(RULES_PATH)

    # Convert rule compliance dict to list with desired fields
    rule_compliance_list = []
    for key, val in rule_compliance_dict.items():
        status = "pass" if val.get("compliance", "").upper() == "YES" else "fail"
        rule_compliance_list.append({
            "rule": val.get("description", ""),
            "status": status,
            "evidence": val.get("evidence", ""),
            "confidence": val.get("confidence", 0)
        })

    final_report = {
        "document_info": {
            "title": "Universal Credit Act 2025",
            "chapter": "22",
            "extraction_date": datetime.now().strftime("%Y-%m-%d")
        },
        "summary": summary,
        "legislative_sections": legislative_sections,
        "rule_compliance": rule_compliance_list
    }

    # Validate report structure
    try:
        validate_report(final_report)
    except ValueError as e:
        print(f"Validation error: {e}")
        return

    # Save final report prettily
    with open(FINAL_REPORT_PATH, 'w', encoding='utf-8') as f:
        json.dump(final_report, f, indent=2, ensure_ascii=False)

    print(f"Final structured JSON report saved to: {FINAL_REPORT_PATH}")

if __name__ == "__main__":
    main()
