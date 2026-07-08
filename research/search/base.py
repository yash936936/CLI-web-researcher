"""
Abstract interface all search providers must implement, plus the shared
SearchResult data structure.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List


@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str = ""


class SearchProvider(ABC):
    """Every concrete search backend (DuckDuckGo, Tavily, SerpAPI...)
    implements this interface so the pipeline can swap providers freely."""

    @abstractmethod
    def search(self, query: str, num_results: int = 6) -> List[SearchResult]:
        """Return a list of SearchResult objects for the given query."""
        raise NotImplementedError
