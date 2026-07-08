# Progress

## Phase 1 — Core Pipeline (MVP) — ✅ Done
- CLI skeleton (`research/cli.py`) with `click`, argument + flag parsing
- DuckDuckGo search provider wired end-to-end (no key required)
- Async fetcher with retry, trafilatura + BeautifulSoup-fallback extractor, boilerplate cleaner
- Per-source LLM summarization + final synthesis pass
- Markdown output with numbered citations

## Phase 2 — Synthesis Quality — ✅ Done
- `report_builder.py` merges summaries, flags contradictions, requires [n] citations
- `citation_formatter.py` produces matching source list
- Prompts centralized in `prompt_templates.py`

## Phase 3 — Pluggable Providers — ✅ Done
- Tavily and SerpAPI search providers implemented
- OpenAI LLM client implemented as an alternate to Anthropic
- All provider selection is config/env driven via `factory.py` modules

## Phase 4 — Performance & Reliability — ✅ Done (baseline)
- Async concurrent fetching (`fetch_all_sync`)
- SQLite page cache with TTL (`utils/cache.py`)
- Basic rate limiter utility (`utils/rate_limiter.py`) — not yet wired into
  the search provider calls; see Open Decisions in PROJECT_DOCUMENTATION.md

## Phase 5 — Polish & Packaging — ✅ Done
- `pyproject.toml` registers `research` as a global CLI command
- Full test suite: 16 tests, all passing, fully mocked (no live network needed)
- README with setup/run/troubleshooting instructions

## Debug Pass (this delivery)
Bugs found and fixed during the debug pass:
1. **Config env vars frozen at import time** — dataclass field defaults were
   evaluated once when `research/config.py` was first imported, so any env
   var set afterward (fresh `.env`, test monkeypatch, etc.) was silently
   ignored. Fixed by switching every field to `field(default_factory=...)`
   so values are read fresh on each `Config()` instantiation, and by having
   `load_config()` re-run the `.env` loader on every call.
2. **OpenAI client used the wrong API key** — `llm/factory.py` was passing
   `config.anthropic_api_key` into `OpenAIClient` instead of a dedicated
   `config.openai_api_key`. Added the missing config field and corrected
   the factory wiring.
3. **Messy/fragile conditional in cache schema setup** — the parent-directory
   `mkdir` check in `utils/cache.py` used a confusing one-liner that didn't
   correctly detect "no parent directory" cases. Rewritten as a clear,
   correct `if` block.

All 16 tests pass after these fixes; see `STATUS.md` for the current
verified state.
