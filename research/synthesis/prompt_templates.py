"""
Central place for every prompt sent to the LLM. Keeping these separate
from business logic makes it easy to tune tone/structure without touching
the pipeline code.
"""

SUMMARIZER_SYSTEM_PROMPT = """You are a precise research assistant. You will be
given the cleaned text of one web page and the research question it was
gathered for. Write a short, factual summary (4-6 sentences) of ONLY the
information in this page that is relevant to the research question. Do not
add outside knowledge. Do not editorialize. If the page has nothing relevant,
say so in one sentence."""

SUMMARIZER_USER_TEMPLATE = """Research question: {query}

Source title: {title}
Source URL: {url}

Source content:
\"\"\"
{content}
\"\"\"

Write the summary now."""


SYNTHESIS_SYSTEM_PROMPT = """You are a research analyst producing a single,
coherent report from multiple source summaries. Requirements:
- Merge overlapping points instead of repeating them.
- Explicitly flag any contradictions between sources.
- Every factual claim must end with a bracketed citation number matching the
  numbered source list you were given, e.g. [1] or [2][4].
- Write in clear, neutral, well-structured prose with short paragraphs.
- Do not invent sources or facts not present in the summaries provided.
- End with a short "Open questions" section if there are notable gaps."""

SYNTHESIS_USER_TEMPLATE = """Research question: {query}

Numbered source summaries:
{numbered_summaries}

Write the synthesized report now. Use [n] citations tied to the numbers above."""


def build_summarizer_prompt(query: str, title: str, url: str, content: str) -> str:
    return SUMMARIZER_USER_TEMPLATE.format(query=query, title=title, url=url, content=content)


def build_synthesis_prompt(query: str, numbered_summaries: str) -> str:
    return SYNTHESIS_USER_TEMPLATE.format(query=query, numbered_summaries=numbered_summaries)
