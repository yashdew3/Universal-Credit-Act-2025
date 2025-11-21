import pdfplumber
from PyPDF2 import PdfReader
import os
from pathlib import Path
import re

INPUT_PDF_PATH = Path(__file__).parent.parent / 'data' / 'input' / 'ukpga_20250022_en.pdf'
OUTPUT_TEXT_PATH = Path(__file__).parent.parent / 'data' / 'output' / 'uk_act_2025_clean_text.txt'

def extract_text_pdfplumber(pdf_path):
    text = []
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                page_text = page.extract_text()
                if page_text:
                    text.append(page_text)
                else:
                    print(f"Warning: No text found on page {page_num}")
        return "\n".join(text)
    except Exception as e:
        print(f"pdfplumber extraction failed: {e}")
        return None

def extract_text_pypdf2(pdf_path):
    text = []
    try:
        reader = PdfReader(str(pdf_path))
        for page_num, page in enumerate(reader.pages, 1):
            page_text = page.extract_text()
            if page_text:
                text.append(page_text)
            else:
                print(f"Warning: No text found on page {page_num}")
        return "\n".join(text)
    except Exception as e:
        print(f"PyPDF2 extraction failed: {e}")
        return None

def clean_text(raw_text):
    # Remove excessive newlines and spaces, trim trailing spaces on lines
    lines = raw_text.splitlines()
    cleaned_lines = []
    for line in lines:
        line = line.strip()
        if line:
            # Reduce multiple spaces to single space
            line = re.sub(r'\s+', ' ', line)
            cleaned_lines.append(line)
        else:
            # For blank lines, keep a single blank line if last line isn't blank
            if len(cleaned_lines) == 0 or cleaned_lines[-1] != '':
                cleaned_lines.append('')
    cleaned_text = "\n".join(cleaned_lines)
    return cleaned_text

def save_text(text, path):
    os.makedirs(path.parent, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    print(f"Clean text saved to: {path}")

def main():
    print(f"Starting extraction from {INPUT_PDF_PATH}")

    # Try pdfplumber first
    text = extract_text_pdfplumber(INPUT_PDF_PATH)
    if not text:
        print("Primary extraction failed, trying PyPDF2 fallback...")
        text = extract_text_pypdf2(INPUT_PDF_PATH)

    if not text:
        print("Extraction failed with both methods. Exiting.")
        return

    print("Raw extraction successful. Cleaning text...")
    clean = clean_text(text)

    save_text(clean, OUTPUT_TEXT_PATH)
    print("PDF Text Extraction completed.")

if __name__ == "__main__":
    main()
