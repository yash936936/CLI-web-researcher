"""
Summarizes each cleaned source individually via the LLM.
"""
from dataclasses import dataclass
from typing import List

from research.llm.base import LLMClient
from research.synthesis.prompt_templates import (
    SUMMARIZER_SYSTEM_PROMPT,
    build_summarizer_prompt,
)


@dataclass
class SourceSummary:
    index: int
    title: str
    url: str
    summary: str


def summarize_source(
    llm: LLMClient, query: str, title: str, url: str, content: str, index: int
) -> SourceSummary:
    prompt = build_summarizer_prompt(query=query, title=title, url=url, content=content)
    summary_text = llm.complete(SUMMARIZER_SYSTEM_PROMPT, prompt, max_tokens=400)
    return SourceSummary(index=index, title=title, url=url, summary=summary_text)


def summarize_all(
    llm: LLMClient, query: str, extracted_pages: List[dict]
) -> List[SourceSummary]:
    """extracted_pages: list of dicts with keys 'title', 'url', 'text'."""
    summaries: List[SourceSummary] = []
    for i, page in enumerate(extracted_pages, start=1):
        summary = summarize_source(
            llm=llm,
            query=query,
            title=page["title"],
            url=page["url"],
            content=page["text"],
            index=i,
        )
        summaries.append(summary)
    return summaries
