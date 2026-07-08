from research.scraper.cleaner import clean_text
from research.scraper.extractor import extract_content

SAMPLE_HTML = """
<html>
<head><title>Test Article Title</title></head>
<body>
<nav>Home | About | Contact</nav>
<article>
<p>This is the first real paragraph of the article, containing enough
content to be considered meaningful body text by the extractor.</p>
<p>This is a second paragraph that continues discussing the topic in
enough detail to also pass the minimum length filter used by the fallback
extractor implementation.</p>
</article>
<footer>Copyright 2026</footer>
</body>
</html>
"""


def test_extract_content_returns_page_with_text():
    page = extract_content("https://example.com/article", SAMPLE_HTML)
    assert page is not None
    assert "first real paragraph" in page.text
    assert page.url == "https://example.com/article"


def test_extract_content_handles_empty_html():
    page = extract_content("https://example.com/empty", "")
    assert page is None


def test_extract_content_handles_junk_html():
    page = extract_content("https://example.com/junk", "<html><body></body></html>")
    assert page is None


def test_clean_text_removes_boilerplate_lines():
    raw = "Subscribe to our newsletter\nReal content line one.\nAccept all cookies\nReal content line two."
    cleaned = clean_text(raw)
    assert "Subscribe to our newsletter" not in cleaned
    assert "Real content line one." in cleaned
    assert "Real content line two." in cleaned


def test_clean_text_truncates_long_content():
    raw = "word " * 5000
    cleaned = clean_text(raw, max_chars=100)
    assert len(cleaned) <= 105  # small buffer for the ellipsis marker


def test_clean_text_handles_empty_string():
    assert clean_text("") == ""
