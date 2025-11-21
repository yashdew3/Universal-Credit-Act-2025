import unittest
from pathlib import Path

OUTPUT_TEXT_PATH = Path(__file__).parent.parent / 'data' / 'output' / 'uk_act_2025_clean_text.txt'

class TestPDFExtraction(unittest.TestCase):

    def test_extraction_file_exists(self):
        """Test that the output text file is created."""
        self.assertTrue(OUTPUT_TEXT_PATH.exists(), f"Extraction output file not found: {OUTPUT_TEXT_PATH}")

    def test_extracted_text_not_empty(self):
        """Test that the extracted text file is not empty."""
        with open(OUTPUT_TEXT_PATH, 'r', encoding='utf-8') as f:
            content = f.read().strip()
        self.assertTrue(len(content) > 1000, "Extracted text is unexpectedly short!")

    def test_extracted_text_contains_keywords(self):
        """Check for presence of key keywords expected in the Universal Credit Act."""
        with open(OUTPUT_TEXT_PATH, 'r', encoding='utf-8') as f:
            content = f.read().lower()

        keywords = [
            "universal credit",
            "standard allowance",
            "limited capability for work",
            "entitlement",
            "claimant",
            "secretary of state"
        ]
        for word in keywords:
            with self.subTest(word=word):
                self.assertIn(word, content, f"Keyword '{word}' not found in extracted text.")

if __name__ == '__main__':
    unittest.main()
