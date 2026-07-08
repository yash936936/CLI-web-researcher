"""
Claude API client used for both per-source summarization and final synthesis.
"""
from research.llm.base import LLMClient


class AnthropicClient(LLMClient):
    def __init__(self, api_key: str, model: str = "claude-sonnet-4-6"):
        if not api_key:
            raise ValueError("Anthropic API key is required for AnthropicClient.")
        try:
            import anthropic
        except ImportError as exc:
            raise ImportError(
                "The 'anthropic' package is not installed. Run: pip install anthropic"
            ) from exc

        self._client = anthropic.Anthropic(api_key=api_key)
        self.model = model

    def complete(self, system_prompt: str, user_prompt: str, max_tokens: int = 1024) -> str:
        response = self._client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
        text_parts = [block.text for block in response.content if getattr(block, "type", "") == "text"]
        return "\n".join(text_parts).strip()
