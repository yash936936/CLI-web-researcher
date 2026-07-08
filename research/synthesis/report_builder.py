"""
Merges per-source summaries into one synthesized report via a final LLM pass.
"""
from typing import List

from research.llm.base import LLMClient
from research.synthesis.prompt_templates import (
    SYNTHESIS_SYSTEM_PROMPT,
    build_synthesis_prompt,
)
from research.synthesis.summarizer import SourceSummary


def build_report(llm: LLMClient, query: str, summaries: List[SourceSummary]) -> str:
    if not summaries:
        return (
            "No usable sources were found or successfully scraped for this "
            "query. Try rephrasing the query or increasing --sources."
        )

    numbered_summaries = "\n\n".join(
        f"[{s.index}] {s.title} ({s.url})\n{s.summary}" for s in summaries
    )
    prompt = build_synthesis_prompt(query=query, numbered_summaries=numbered_summaries)
    return llm.complete(SYNTHESIS_SYSTEM_PROMPT, prompt, max_tokens=1600)
