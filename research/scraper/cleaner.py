"""
Final cleanup pass on extracted text before it goes to the LLM:
collapses whitespace, drops boilerplate lines (cookie banners, "subscribe"
prompts, etc.), and truncates to a safe max length per source.
"""
import re

BOILERPLATE_PATTERNS = [
    r"^\s*cookie(s)?\s+policy",
    r"^\s*subscribe\s+to\s+our\s+newsletter",
    r"^\s*accept\s+all\s+cookies",
    r"^\s*sign\s+up\s+for\s+our",
    r"^\s*advertisement\s*$",
    r"^\s*share\s+this\s+article",
]

_BOILERPLATE_RE = re.compile("|".join(BOILERPLATE_PATTERNS), re.IGNORECASE)


def clean_text(text: str, max_chars: int = 8000) -> str:
    if not text:
        return ""

    lines = text.splitlines()
    kept_lines = [line for line in lines if not _BOILERPLATE_RE.match(line.strip())]
    cleaned = "\n".join(kept_lines)

    # Collapse 3+ blank lines down to a single blank line.
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    cleaned = cleaned.strip()

    if len(cleaned) > max_chars:
        cleaned = cleaned[:max_chars].rsplit(" ", 1)[0] + " …"

    return cleaned
