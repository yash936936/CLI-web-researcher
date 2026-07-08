import os
import tempfile
from unittest.mock import patch

from click.testing import CliRunner

from research.cli import main
from research.llm.base import LLMClient
from research.search.base import SearchResult

FAKE_HTML = """
<html><head><title>Fake Article</title></head>
<body><article>
<p>This paragraph contains enough real-looking content to survive the
extractor's minimum length filter for a meaningful body of text.</p>
<p>Here is a second paragraph adding more detail so the extractor has
plenty of material to work with during this end-to-end test run.</p>
</article></body></html>
"""


class FakeLLM(LLMClient):
    def complete(self, system_prompt, user_prompt, max_tokens=1024):
        if "Write the synthesized report now" in user_prompt:
            return "This is the final synthesized report with a citation [1]."
        return "This is a per-source summary."


def test_full_pipeline_end_to_end(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "fake-key-for-test")
    monkeypatch.setenv("SEARCH_PROVIDER", "duckduckgo")

    fake_results = [SearchResult(title="Fake Page", url="https://example.com/fake", snippet="snippet")]

    class FakeFetchResult:
        def __init__(self, url, html):
            self.url = url
            self.html = html
            self.status_code = 200
            self.error = None

    with tempfile.TemporaryDirectory() as tmp_dir:
        with patch("research.cli.get_search_provider") as mock_get_search, \
             patch("research.cli.fetch_all_sync", return_value=[FakeFetchResult("https://example.com/fake", FAKE_HTML)]), \
             patch("research.cli.get_llm_client", return_value=FakeLLM()):

            mock_provider = mock_get_search.return_value
            mock_provider.search.return_value = fake_results

            runner = CliRunner()
            result = runner.invoke(main, ["test query", "--output", tmp_dir, "--quiet"])

            assert result.exit_code == 0, result.output
            output_path = result.output.strip().splitlines()[-1]
            assert os.path.exists(output_path)

            content = open(output_path, encoding="utf-8").read()
            assert "test query" in content.lower() or "Test Query" in content
            assert "[1]" in content
            assert "Sources" in content


def test_cli_fails_gracefully_with_no_search_results(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "fake-key-for-test")

    with patch("research.cli.get_search_provider") as mock_get_search:
        mock_provider = mock_get_search.return_value
        mock_provider.search.return_value = []

        runner = CliRunner()
        result = runner.invoke(main, ["empty query"])

        assert result.exit_code != 0


def test_cli_fails_gracefully_without_api_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("SEARCH_PROVIDER", "duckduckgo")

    runner = CliRunner()
    result = runner.invoke(main, ["some query"])

    assert result.exit_code != 0
