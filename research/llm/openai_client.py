"""
Optional alternate LLM backend using OpenAI's API.
"""
from research.llm.base import LLMClient


class OpenAIClient(LLMClient):
    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        if not api_key:
            raise ValueError("OpenAI API key is required for OpenAIClient.")
        try:
            import openai
        except ImportError as exc:
            raise ImportError(
                "The 'openai' package is not installed. Run: pip install openai"
            ) from exc

        self._client = openai.OpenAI(api_key=api_key)
        self.model = model

    def complete(self, system_prompt: str, user_prompt: str, max_tokens: int = 1024) -> str:
        response = self._client.chat.completions.create(
            model=self.model,
            max_tokens=max_tokens,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return (response.choices[0].message.content or "").strip()
