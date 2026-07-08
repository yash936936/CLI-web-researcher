"""
Extracts the main readable content (title + body text) from raw HTML,
stripping navigation, ads, and boilerplate.
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class ExtractedPage:
    url: str
    title: str
    text: str


def extract_content(url: str, html: str) -> Optional[ExtractedPage]:
    """Uses trafilatura as the primary extractor (best accuracy for
    article-style content), with a BeautifulSoup fallback if trafilatura
    finds nothing usable."""
    if not html:
        return None

    text = ""
    title = ""

    try:
        import trafilatura

        extracted = trafilatura.extract(html, include_comments=False, include_tables=False)
        if extracted:
            text = extracted.strip()
        metadata = trafilatura.extract_metadata(html)
        if metadata and metadata.title:
            title = metadata.title
    except Exception:
        # trafilatura can raise on malformed HTML in rare cases -- fall through
        # to the BeautifulSoup fallback below instead of failing the whole run.
        pass

    if not text:
        text, fallback_title = _fallback_extract(html)
        title = title or fallback_title

    if not text or len(text.strip()) < 50:
        return None

    return ExtractedPage(url=url, title=title or url, text=text.strip())


def _fallback_extract(html: str):
    """Very simple BeautifulSoup-based fallback when trafilatura can't
    find enough content (e.g. heavily JS-rendered pages)."""
    try:
        from bs4 import BeautifulSoup
    except ImportError:
        return "", ""

    soup = BeautifulSoup(html, "html.parser")

    for tag in soup(["script", "style", "nav", "footer", "header", "aside", "noscript"]):
        tag.decompose()

    title_tag = soup.find("title")
    title = title_tag.get_text(strip=True) if title_tag else ""

    paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all("p")]
    text = "\n\n".join(p for p in paragraphs if len(p) > 40)
    return text, title
