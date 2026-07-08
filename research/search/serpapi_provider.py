"""
SerpAPI search backend (Google results via SerpAPI). Requires SERPAPI_API_KEY.
"""
from typing import List

import httpx

from research.search.base import SearchProvider, SearchResult

SERPAPI_ENDPOINT = "https://serpapi.com/search"


class SerpApiProvider(SearchProvider):
    def __init__(self, api_key: str, timeout: int = 15):
        if not api_key:
            raise ValueError("SerpAPI key is required for SerpApiProvider.")
        self.api_key = api_key
        self.timeout = timeout

    def search(self, query: str, num_results: int = 6) -> List[SearchResult]:
        params = {
            "q": query,
            "api_key": self.api_key,
            "num": num_results,
            "engine": "google",
        }
        response = httpx.get(SERPAPI_ENDPOINT, params=params, timeout=self.timeout)
        response.raise_for_status()
        data = response.json()

        results: List[SearchResult] = []
        for item in data.get("organic_results", [])[:num_results]:
            results.append(
                SearchResult(
                    title=item.get("title", "") or "",
                    url=item.get("link", "") or "",
                    snippet=item.get("snippet", "") or "",
                )
            )
        return [r for r in results if r.url]
