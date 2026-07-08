"""
Factory that returns the right LLMClient instance based on config.
"""
from research.config import Config
from research.llm.base import LLMClient


def get_llm_client(config: Config) -> LLMClient:
    provider = config.llm_provider.lower()

    if provider == "anthropic":
        from research.llm.anthropic_client import AnthropicClient
        return AnthropicClient(api_key=config.anthropic_api_key, model=config.llm_model)

    if provider == "openai":
        from research.llm.openai_client import OpenAIClient
        return OpenAIClient(api_key=config.openai_api_key, model=config.llm_model)

    raise ValueError(
        f"Unknown LLM_PROVIDER '{config.llm_provider}'. Valid options: anthropic, openai."
    )
