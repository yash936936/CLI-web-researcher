"""
Abstract interface for LLM clients so the synthesis layer isn't tied
to one provider.
"""
from abc import ABC, abstractmethod


class LLMClient(ABC):
    @abstractmethod
    def complete(self, system_prompt: str, user_prompt: str, max_tokens: int = 1024) -> str:
        """Send a single-turn prompt and return the model's text response."""
        raise NotImplementedError
