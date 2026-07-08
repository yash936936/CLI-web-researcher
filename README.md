# One Command Web Researcher

Run one command, get a cited research report:

```bash
research "impact of RBI repo rate hikes on Indian startups 2026"
```

It searches the web, scrapes and cleans the top results, summarizes each
source with Claude, synthesizes everything into one coherent report, and
saves it as a citation-backed Markdown file in `reports/`.

---

## 1. Setup

**Requirements:** Python 3.9+

```bash
# 1. Unzip and enter the project
cd one-command-web-researcher

# 2. Create and activate a virtual environment
python -m venv .venv

# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# Windows (Git Bash):
source .venv/Scripts/activate
# macOS / Linux:
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Install the project itself (registers the `research` command)
pip install -e .
```

## 2. Configure your API key

```bash
# Copy the template
cp .env.example .env       # macOS/Linux/Git Bash
copy .env.example .env     # Windows CMD
```

Open `.env` and set at minimum:

```
ANTHROPIC_API_KEY=sk-ant-...
```

The default config (`SEARCH_PROVIDER=duckduckgo`) needs no search API key.
If you want to use Tavily or SerpAPI instead, set `SEARCH_PROVIDER` and the
matching key in `.env`.

## 3. Run it

```bash
research "your research question here"
```

Useful flags:

```bash
research "your question" --sources 10        # gather more sources
research "your question" --output ./my-notes # custom output folder
research "your question" --quiet             # only print the file path
```

Each run writes a Markdown file like `reports/your-question-2026-07-09.md`
containing the synthesized report and a numbered source list.

## 4. Run the test suite

The test suite uses mocked search/LLM calls, so it runs offline with no API
key required:

```bash
pytest -q
```

You should see all tests pass (16 tests as of this version).

## 5. Project layout

See `PROJECT_DOCUMENTATION.md` for the full breakdown of folder structure,
file-by-file responsibilities, app flow, and the phased build roadmap.

## 6. Switching providers

Edit `.env`:

```
SEARCH_PROVIDER=tavily      # or serpapi, or duckduckgo
TAVILY_API_KEY=...
LLM_PROVIDER=openai         # or anthropic
OPENAI_API_KEY=...
```

## 7. Troubleshooting

- **"ANTHROPIC_API_KEY is not set"** — you haven't created `.env` from
  `.env.example`, or forgot to paste in a key.
- **No search results** — try a more specific or differently phrased query.
- **"Could not extract usable content from any source"** — the scraped
  pages were too thin (paywalled, JS-only, etc.); try `--sources 10` to
  pull more candidates.
- **Windows Git Bash multi-line paste issues** — paste commands one line
  at a time, as with other projects on this setup.
