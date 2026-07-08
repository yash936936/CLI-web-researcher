"""
Formats the numbered source list that goes at the bottom of the report,
matching the [n] citation markers the synthesis pass produces.
"""
from typing import List

from research.synthesis.summarizer import SourceSummary


def format_source_list(summaries: List[SourceSummary]) -> str:
    if not summaries:
        return ""
    lines = ["## Sources", ""]
    for s in summaries:
        lines.append(f"[{s.index}] {s.title} — {s.url}")
    return "\n".join(lines)
