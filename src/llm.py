import os
import requests
from dotenv import load_dotenv

from .config import MAX_NEW_TOKENS

load_dotenv()


class LegalLLM:
    def __init__(self):
        self.api_url = os.getenv("LLM_API_URL")

        if not self.api_url:
            raise ValueError(
                "LLM_API_URL is not configured in .env"
            )

    def generate(
        self,
        prompt: str,
        max_new_tokens: int = MAX_NEW_TOKENS
    ) -> str:

        response = requests.post(
            self.api_url,
            json={
                "prompt": prompt,
                "max_new_tokens": max_new_tokens,
            },
            timeout=300,
        )

        if not response.ok:
            raise RuntimeError(
                f"LLM API Error {response.status_code}: "
                f"{response.text}"
            )

        try:
            data = response.json()
        except ValueError:
            raise RuntimeError(
                f"LLM API returned non-JSON response: {response.text}"
            )

        if "answer" not in data:
            raise RuntimeError(
                f"LLM API response does not contain 'answer': {data}"
            )

        return data["answer"]