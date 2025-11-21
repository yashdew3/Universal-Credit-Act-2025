# 🛠️ Universal Credit Act 2025: AI Analysis Agent

This repository contains a comprehensive AI-driven pipeline to analyze the Universal Credit Act 2025.

## 📌 Project Overview

The AI agent reads the Act PDF, extracts text, summarizes key points, analyzes legislative sections, checks rule compliance, and generates a structured final JSON report.

## 🚀 Features

- **PDF Text Extraction:** Robust extraction using pdfplumber and PyPDF2 fallbacks.
- **Document Summarization:** Concise bullet point summaries using Gemini 2.5 LLM.
- **Legislative Analysis:** Targeted extraction of definitions, obligations, eligibility, penalties, and more.
- **Rule Compliance Checking:** Validates 6 legislative rules with LLM-generated confidence and evidence.
- **Pipeline Orchestration:** Seamlessly integrates all modules with error handling and progress indication.
- **Final Report:** Outputs well-structured JSON report for downstream applications.

## 📁 Project Structure
```bash
Universal-Credit-Act-2025/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── config.yaml                 # API keys and config (not committed with secrets)
├── data/
│   ├── input/
│   │   └── ukpga_20250022_en.pdf  # Input PDF
│   └── output/
│       ├── uk_act_2025_clean_text.txt
│       ├── summary_bullet_points.txt
│       ├── legislative_analysis.json
│       ├── rule_check_results.json
│       └── main_report.json
├── src/
│   ├── __init__.py
│   ├── main.py                    # Orchestrator pipeline
│   ├── main_report_generator.py  # Final JSON report creator
│   ├── pdf_extractor.py           # PDF extraction logic
│   ├── summarizer.py             # Summarization logic
│   ├── legislative_analyzer.py   # Legislative section extraction
│   ├── rule_checker.py           # Rule compliance validation
│   └── utils/
│       ├── __init__.py
│       ├── llm_client.py         # LLM API client interface
│       └── json_handler.py       # Optional helpers for JSON manipulation
├── tests/
│   ├── test_pdf_extractor.py
│   └── test_summarizer.py        # (optional) Unit tests
└── docs/
    └── architecture.md           # Project architecture and design
```

- `config/` — API keys and configuration files (ignored by git)
- `data/input/` — Source Universal Credit Act PDF
- `data/output/` — Extraction outputs, summaries, analyses, and JSON reports
- `src/` — Core Python modules for each task
- `tests/` — Unit tests (optional)
- `docs/` — Design and architecture documentation

## 📦 Setup and Installation

### 1. Clone the repository:

```bash 
git clone https://github.com/yashdew3/Universal-Credit-Act-2025.git
cd Universal-Credit-Act-2025
```

### 2. Create and activate a Python virtual environment (Windows example):
```bash
python -m venv .venv
..venv\Scripts\Activate
```

### 3. Install the dependencies:
```bash
pip install -r requirements.txt
```
### 4. Configure API keys:
```bash
Create `config/config.yaml` with your Gemini API key:
llm_provider: "gemini"
gemini_api_key: "YOUR_GEMINI_API_KEY"
model: "models/gemini-2.5-flash-latest"
temperature: 0.2
max_tokens: 2048
```

### 5. Place the Universal Credit Act PDF into:
```
 `data/input/ukpga_20250022_en.pdf`
```
---
## Running the Pipeline
From the project root, run:
```bash
python -m src.main
```

This will process and generate outputs step-by-step, finally producing `data/output/main_report.json`.

## ✨ Output

- Final structured JSON report:
  `data/output/main_report.json`

- Intermediate outputs in `data/output/` folder.

## 🧠 Technologies Used

- Python 3.9+
- pdfplumber, PyPDF2
- Google Gemini 2.5 Flash LLM
- LangChain (optional)
- pyyaml, tqdm, sentence-transformers

## 📌 Future Work

- Add CI/CD with automated tests
- Enhance prompt engineering for LLM accuracy
- Expand to multi-document analysis
- Build interactive frontend for report exploration

## License

MIT License

---

## 🤝 Contributing

Contributions are welcome! Please open an issue or submit a PR for enhancements or fixes. Feel free to check the [issues page](https://github.com/yashdew3/Universal-Credit-Act-2025/issues) (if you have one) or open a new issue to discuss changes. Pull requests are also appreciated.

---


## 🧑‍💻 Author

- Built by **Yash Dewangan**
- Github: [YashDewangan](https://github.com/yashdew3)
- Email: [yashdew06@gmail.com](mailto:yashdew06@gmail.com)
- Linkedin: [YashDewangan](https://www.linkedin.com/in/yash-dewangan/)

