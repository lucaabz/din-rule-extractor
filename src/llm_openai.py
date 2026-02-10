import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

from .llm_base import LLMClient
from .models import Rule


class OpenAIClient(LLMClient):

    def __init__(self, model: str = "gpt-5-mini"):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError(
                "OPENAI_API_KEY environment variable not set. "
            )
        self.client = OpenAI(api_key=api_key)
        self.model = model

    def extract_rules(self, text: str) -> list[Rule]:
        prompt = self._build_prompt(text)

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
        )

        response_text = response.choices[0].message.content
        return self._parse_response(response_text)
