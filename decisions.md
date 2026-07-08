# Decisions

## D1 — Default search provider: DuckDuckGo
No API key required, so the project runs out of the box with only an
Anthropic key. Tavily and SerpAPI are available as drop-in swaps via
`SEARCH_PROVIDER` in `.env` for better relevance/quality when a key is
available.

## D2 — Config values read via `field(default_factory=...)`, not plain defaults
Plain `os.environ.get(...)` as a dataclass default is evaluated once at
class-definition time (i.e. on first import of `research/config.py`), not
per-instantiation. That breaks any workflow where env vars are set after
import — tests using `monkeypatch`, a `.env` written after the process
started, or programmatic use of the library in a long-running process.
`default_factory` defers the read to instantiation time, and `load_config()`
re-runs the `.env` loader on every call so this stays correct.

## D3 — trafilatura primary, BeautifulSoup fallback for extraction
trafilatura gives materially better results on article-style pages, but can
return nothing on heavily JS-rendered or unusually structured pages. Rather
than fail the whole source, `extractor.py` falls back to a simple
paragraph-based BeautifulSoup extraction so partial content still reaches
the summarizer instead of being dropped.

## D4 — Per-source summarization before final synthesis (two-pass LLM design)
Sending all raw scraped pages directly into one big synthesis prompt would
blow past context limits fast and make citation tracking unreliable. Instead:
pass 1 summarizes each source individually (short, factual, tied to the
query), pass 2 synthesizes across the numbered summaries with a citation
requirement. This keeps prompts small, testable in isolation, and keeps
citations traceable to a specific numbered source.

## D5 — SQLite over Redis/external cache
The tool is a single-user CLI, not a service — a file-based SQLite cache
needs no extra infrastructure and is good enough for the target use case
(avoid re-scraping the same URL across nearby runs).

## D6 — Rate limiter exists but isn't wired in yet (open item)
`utils/rate_limiter.py` is implemented and unit-testable but not yet called
from the search/fetch layer. Low risk at current usage volume (a handful of
sources per run), but should be wired in before scaling to larger
`--sources` counts or heavier automated use, to stay polite to target sites
and search APIs.

## D7 — Click over argparse/Typer
`click` gives clean flag parsing and a `CliRunner` test harness
(`click.testing.CliRunner`) that made the end-to-end CLI test
straightforward to write with fully mocked dependencies.
