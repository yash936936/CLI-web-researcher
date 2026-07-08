"""
Free, no-API-key search backend using the `ddgs` package (the project
formerly known as `duckduckgo-search`, which renamed itself upstream and
now prints a deprecation warning / may stop working entirely on old
installs). This is the default fallback provider.
"""
from typing import List

from research.search.base import SearchProvider, SearchResult


class DuckDuckGoProvider(SearchProvider):
    def __init__(self):
        # Imported lazily so the rest of the app doesn't hard-fail if the
        # optional dependency isn't installed and a different provider is used.
        # Prefer the new `ddgs` package; fall back to the old
        # `duckduckgo_search` name for users who haven't upgraded yet.
        try:
            from ddgs import DDGS
        except ImportError:
            try:
                from duckduckgo_search import DDGS
            except ImportError as exc:
                raise ImportError(
                    "No DuckDuckGo search backend is installed. Run: "
                    "pip install ddgs"
                ) from exc
        self._ddgs_cls = DDGS

    def search(self, query: str, num_results: int = 6) -> List[SearchResult]:
        results: List[SearchResult] = []
        with self._ddgs_cls() as ddgs:
            for item in ddgs.text(query, max_results=num_results):
                results.append(
                    SearchResult(
                        title=item.get("title", "") or "",
                        url=item.get("href", "") or item.get("url", "") or "",
                        snippet=item.get("body", "") or "",
                    )
                )
        return [r for r in results if r.url]
