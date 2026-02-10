import ollama

from .llm_base import LLMClient
from .models import Rule

class OllamaClient(LLMClient):

    def __init__(self, model: str = "llama3.2"):
        self.model = model

    def extract_rules(self, text: str) -> list[Rule]:
        prompt = self._build_prompt(text)

        response = ollama.chat(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
        )

        response_text = response["message"]["content"]
        return self._parse_response(response_text)
