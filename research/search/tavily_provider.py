"""
Tavily search backend -- built specifically for LLM research pipelines.
Requires TAVILY_API_KEY.
"""
from typing import List

import httpx

from research.search.base import SearchProvider, SearchResult

TAVILY_ENDPOINT = "https://api.tavily.com/search"


class TavilyProvider(SearchProvider):
    def __init__(self, api_key: str, timeout: int = 15):
        if not api_key:
            raise ValueError("Tavily API key is required for TavilyProvider.")
        self.api_key = api_key
        self.timeout = timeout

    def search(self, query: str, num_results: int = 6) -> List[SearchResult]:
        payload = {
            "api_key": self.api_key,
            "query": query,
            "max_results": num_results,
            "search_depth": "advanced",
        }
        response = httpx.post(TAVILY_ENDPOINT, json=payload, timeout=self.timeout)
        response.raise_for_status()
        data = response.json()

        results: List[SearchResult] = []
        for item in data.get("results", []):
            results.append(
                SearchResult(
                    title=item.get("title", "") or "",
                    url=item.get("url", "") or "",
                    snippet=item.get("content", "") or "",
                )
            )
        return [r for r in results if r.url]
