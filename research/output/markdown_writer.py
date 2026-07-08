"""
Writes the final synthesized report + source list to a Markdown file.
"""
import re
from datetime import datetime
from pathlib import Path
from typing import List

from research.synthesis.summarizer import SourceSummary


def _slugify(text: str, max_len: int = 60) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:max_len] or "query"


def write_report(
    query: str,
    report_body: str,
    summaries: List[SourceSummary],
    output_dir: str = "reports",
) -> Path:
    from research.output.citation_formatter import format_source_list

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d")
    filename = f"{_slugify(query)}-{timestamp}.md"
    filepath = out_dir / filename

    source_list = format_source_list(summaries)
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    content = (
        f"# Research Report: {query}\n\n"
        f"*Generated on {generated_at} by One Command Web Researcher*\n\n"
        f"---\n\n"
        f"{report_body.strip()}\n\n"
        f"---\n\n"
        f"{source_list}\n"
    )

    filepath.write_text(content, encoding="utf-8")
    return filepath
