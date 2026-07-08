# One Command Web Researcher — Project Documentation

## 1. Context & Idea

Researching a topic manually is slow: open a search engine, click through five or six tabs, skim each page, cross-check facts, then stitch it all into notes. **One Command Web Researcher (OCWR)** collapses that entire loop into a single terminal command.

```bash
research "impact of RBI repo rate hikes on Indian startups 2026"
```

Run that, and the tool searches the web, pulls the most relevant pages, extracts the real content (not ads/nav junk), sends it to an LLM for synthesis, and drops a clean Markdown report on disk — complete with citations back to the original sources.

The target user is a developer, student, or founder who wants a fast, sourced answer to a research question without opening a browser. It's built as a CLI-first tool so it can be scripted, piped, or wired into other agentic workflows later (which lines up well with the AURA-style automation work already in progress).

**Core design goals:**
- One command in, one report out — no multi-step wizard.
- Every claim in the final report is traceable to a source URL.
- Works with pluggable search backends and pluggable LLM providers.
- Fast enough to feel like a tool, not a batch job (target: under 60 seconds for a standard query).

---

## 2. Project Structure

```
one-command-web-researcher/
│
├── research/                     # Core package
│   ├── __init__.py
│   ├── cli.py                    # Entry point — argument parsing, orchestration trigger
│   ├── config.py                 # Loads .env, API keys, user settings
│   │
│   ├── search/
│   │   ├── __init__.py
│   │   ├── base.py               # Abstract SearchProvider interface
│   │   ├── serpapi_provider.py    # SerpAPI implementation
│   │   ├── tavily_provider.py     # Tavily implementation (research-oriented search)
│   │   └── duckduckgo_provider.py # Free fallback, no API key needed
│   │
│   ├── scraper/
│   │   ├── __init__.py
│   │   ├── fetcher.py             # Async HTTP fetching (httpx)
│   │   ├── extractor.py           # Readability-style main-content extraction
│   │   └── cleaner.py             # Strips boilerplate, ads, nav, scripts
│   │
│   ├── synthesis/
│   │   ├── __init__.py
│   │   ├── prompt_templates.py    # System/user prompts for the LLM pass
│   │   ├── summarizer.py          # Per-source summarization
│   │   └── report_builder.py      # Merges summaries into one coherent report
│   │
│   ├── llm/
│   │   ├── __init__.py
│   │   ├── base.py                # Abstract LLM client interface
│   │   ├── anthropic_client.py    # Claude API integration
│   │   └── openai_client.py       # Optional alternate provider
│   │
│   ├── output/
│   │   ├── __init__.py
│   │   ├── markdown_writer.py     # Writes final .md report
│   │   └── citation_formatter.py  # Formats inline citations + source list
│   │
│   └── utils/
│       ├── __init__.py
│       ├── logger.py
│       ├── cache.py               # Caches fetched pages to avoid re-scraping
│       └── rate_limiter.py
│
├── tests/
│   ├── test_search.py
│   ├── test_scraper.py
│   ├── test_synthesis.py
│   └── test_cli_e2e.py
│
├── reports/                       # Default output directory for generated reports
│
├── .env.example                   # Template for API keys
├── requirements.txt
├── pyproject.toml                 # Packaging + CLI entry point registration
├── README.md
├── progress.md                    # Phase tracking (per Yash's usual convention)
├── decisions.md                   # Architectural decision log
└── STATUS.md                      # Current build status snapshot
```

---

## 3. File Details & Summary

| File / Module | Responsibility |
|---|---|
| `cli.py` | Parses the single command (`research "<query>"`), reads flags (`--depth`, `--sources`, `--output`), and drives the pipeline: search → scrape → synthesize → write. |
| `config.py` | Loads API keys (search provider, LLM provider) from `.env`, validates presence before running. |
| `search/base.py` | Defines `SearchProvider.search(query, num_results) -> List[SearchResult]` so backends are swappable. |
| `search/serpapi_provider.py` / `tavily_provider.py` / `duckduckgo_provider.py` | Concrete implementations. Tavily is preferred by default since it's built for LLM research pipelines; DuckDuckGo is the no-key fallback. |
| `scraper/fetcher.py` | Fetches raw HTML for each result URL concurrently (async, with timeout + retry). |
| `scraper/extractor.py` | Pulls the main readable content from HTML (title, body text, publish date if present). |
| `scraper/cleaner.py` | Removes nav bars, ads, cookie banners, and script/style noise before content reaches the LLM. |
| `synthesis/summarizer.py` | Sends each cleaned page (chunked if long) to the LLM and gets a short, sourced summary. |
| `synthesis/report_builder.py` | Combines all per-source summaries into one structured report with a synthesis pass that resolves contradictions and merges overlapping points. |
| `synthesis/prompt_templates.py` | Central place for all prompts — keeps prompt tuning out of business logic. |
| `llm/anthropic_client.py` | Wraps calls to the Claude API for both summarization and final synthesis. |
| `output/markdown_writer.py` | Writes the final `.md` file to `reports/`, named by query + timestamp. |
| `output/citation_formatter.py` | Ensures every synthesized claim links back to `[1]`, `[2]` style source markers with a reference list at the bottom. |
| `utils/cache.py` | Local cache (SQLite or JSON) keyed by URL hash, so re-running similar queries doesn't re-scrape unchanged pages. |
| `utils/rate_limiter.py` | Prevents hammering search APIs or target sites too fast. |
| `tests/test_cli_e2e.py` | Runs a full mock pipeline (fake search results → fake HTML → fake LLM response) to confirm the whole flow wires together. |

---

## 4. App Flow (What Happens When You Run the Command)

```
$ research "latest developments in solid-state batteries"

1. CLI parses the query and any flags (e.g. --depth=5, --output=./reports)
2. SearchProvider.search() fires → returns top N result URLs + titles + snippets
3. Fetcher pulls raw HTML for each URL concurrently (async batch)
4. Extractor + Cleaner strip each page down to clean readable text
5. Summarizer sends each cleaned page to Claude → gets a short sourced summary
6. ReportBuilder merges summaries → one synthesis pass resolves overlaps/conflicts
7. CitationFormatter attaches [1][2][3]-style markers tied to the source list
8. MarkdownWriter saves the final report to reports/<query>-<timestamp>.md
9. CLI prints the file path + a short terminal preview of the summary
```

**Example terminal output:**
```
✓ Found 8 sources
✓ Scraped 8/8 pages
✓ Summarized 8 sources
✓ Synthesized final report
📄 Saved to: reports/solid-state-batteries-2026-07-09.md

Preview:
Solid-state battery development has accelerated in 2026, with three
manufacturers announcing pilot production lines [1][3]. Energy density
gains of 20-40% over lithium-ion are reported, though cost-per-kWh
remains the primary blocker to mass adoption [2][4][7]...
```

---

## 5. Project Flow (Build/Development Roadmap)

**Phase 1 — Core Pipeline (MVP)**
- CLI skeleton with argument parsing
- One search provider (DuckDuckGo, no key needed) wired end-to-end
- Basic fetch + extract + clean
- Single-pass LLM summarization per source
- Plain Markdown output, no citations yet

**Phase 2 — Synthesis Quality**
- Add report_builder synthesis pass (merge, dedupe, resolve conflicts across sources)
- Add citation formatting tied to source list
- Add prompt tuning in `prompt_templates.py` for tone/structure control

**Phase 3 — Pluggable Providers**
- Add SerpAPI and Tavily as alternate search backends
- Add OpenAI as alternate LLM backend
- Config-driven provider selection via `.env`

**Phase 4 — Performance & Reliability**
- Async concurrent fetching with timeout/retry
- Local cache layer to skip re-scraping unchanged URLs
- Rate limiting to stay polite with target sites and APIs

**Phase 5 — Polish & Packaging**
- `pyproject.toml` entry point so `research` works as a global CLI command after `pip install`
- Full test suite (unit + e2e mock pipeline)
- README with install/usage docs, `progress.md`/`decisions.md`/`STATUS.md` kept current per gate-driven workflow

**Gate rule:** each phase is fully tested and verified before moving to the next — consistent with the AURA workflow convention already in use.

---

## 6. Tech Stack Summary

| Layer | Choice | Why |
|---|---|---|
| CLI | `click` or `typer` | Clean argument parsing, easy to extend with flags |
| HTTP | `httpx` (async) | Concurrent fetching without blocking |
| Extraction | `trafilatura` or `readability-lxml` | Reliable main-content extraction from noisy HTML |
| LLM | Anthropic Claude API | Summarization + synthesis reasoning |
| Search | Tavily / SerpAPI / DuckDuckGo | Pluggable, with a free no-key fallback |
| Cache | SQLite (via `sqlite3`) | Lightweight, no extra service needed |
| Packaging | `pyproject.toml` | Installable as a real CLI tool |

---

## 7. Open Decisions (to revisit as build progresses)

- Default search provider: DuckDuckGo (free) vs Tavily (better relevance, needs key) — leaning Tavily as default with DuckDuckGo as fallback.
- Report depth control: should `--depth` control number of sources, or synthesis thoroughness, or both?
- Caching TTL: how long before a cached page is considered stale for a re-run?
