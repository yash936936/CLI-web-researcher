"""
Factory that returns the right SearchProvider instance based on config.
"""
from research.config import Config
from research.search.base import SearchProvider


def get_search_provider(config: Config) -> SearchProvider:
    provider = config.search_provider.lower()

    if provider == "duckduckgo":
        from research.search.duckduckgo_provider import DuckDuckGoProvider
        return DuckDuckGoProvider()

    if provider == "tavily":
        from research.search.tavily_provider import TavilyProvider
        return TavilyProvider(api_key=config.tavily_api_key, timeout=config.request_timeout)

    if provider == "serpapi":
        from research.search.serpapi_provider import SerpApiProvider
        return SerpApiProvider(api_key=config.serpapi_api_key, timeout=config.request_timeout)

    raise ValueError(
        f"Unknown SEARCH_PROVIDER '{config.search_provider}'. "
        "Valid options: duckduckgo, tavily, serpapi."
    )
