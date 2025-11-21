import yaml
import google.generativeai as genai
from pathlib import Path

class LLMClient:
    def __init__(self, config_path=None):
        if config_path is None:
            # Resolve config path relative to current working directory (run from project root)
            project_root = Path.cwd()
            config_path = project_root / 'config' / 'config.yaml'

        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)

        self.model = config['model']
        self.temperature = config.get('temperature', 0.2)
        genai.configure(api_key=config['gemini_api_key'])
        self.client = genai.GenerativeModel(self.model)
    
    def complete(self, prompt, max_retries=3):
        for attempt in range(1, max_retries + 1):
            try:
                response = self.client.generate_content(
                    prompt,
                    generation_config={
                        'temperature': self.temperature,
                        'max_output_tokens': 2048
                    }
                )
                # Check if the response contains valid text part
                if response and hasattr(response, 'text') and response.text:
                    return response.text.strip()
                else:
                    print(f"Attempt {attempt}: No valid content returned by LLM.")
            except Exception as e:
                print(f"Attempt {attempt}: Exception during LLM call: {e}")

        raise RuntimeError(f"Failed to get valid response from LLM after {max_retries} attempts.")
