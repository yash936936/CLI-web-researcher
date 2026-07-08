from unittest.mock import MagicMock, patch

from research.search.base import SearchResult
from research.search.tavily_provider import TavilyProvider
from research.search.serpapi_provider import SerpApiProvider


def test_tavily_provider_parses_results():
    provider = TavilyProvider(api_key="fake-key")
    fake_response = MagicMock()
    fake_response.raise_for_status = MagicMock()
    fake_response.json.return_value = {
        "results": [
            {"title": "A", "url": "https://a.com", "content": "content a"},
            {"title": "B", "url": "https://b.com", "content": "content b"},
        ]
    }
    with patch("research.search.tavily_provider.httpx.post", return_value=fake_response) as mock_post:
        results = provider.search("test query", num_results=2)

    assert mock_post.called
    assert len(results) == 2
    assert isinstance(results[0], SearchResult)
    assert results[0].url == "https://a.com"


def test_tavily_provider_requires_api_key():
    try:
        TavilyProvider(api_key="")
        assert False, "Expected ValueError for missing API key"
    except ValueError:
        pass


def test_serpapi_provider_parses_organic_results():
    provider = SerpApiProvider(api_key="fake-key")
    fake_response = MagicMock()
    fake_response.raise_for_status = MagicMock()
    fake_response.json.return_value = {
        "organic_results": [
            {"title": "A", "link": "https://a.com", "snippet": "snippet a"},
        ]
    }
    with patch("research.search.serpapi_provider.httpx.get", return_value=fake_response):
        results = provider.search("test query", num_results=1)

    assert len(results) == 1
    assert results[0].title == "A"


def test_search_factory_raises_on_unknown_provider():
    from research.config import Config
    from research.search.factory import get_search_provider

    config = Config(search_provider="not-a-real-provider")
    try:
        get_search_provider(config)
        assert False, "Expected ValueError for unknown provider"
    except ValueError:
        pass
