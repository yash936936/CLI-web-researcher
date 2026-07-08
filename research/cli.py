"""
CLI entry point. This is what runs when you type:

    research "your query here"

It drives the full pipeline: search -> fetch -> extract -> clean ->
summarize -> synthesize -> write report.
"""
import sys

import click

from research.config import load_config
from research.llm.factory import get_llm_client
from research.output.markdown_writer import write_report
from research.scraper.cleaner import clean_text
from research.scraper.extractor import extract_content
from research.scraper.fetcher import fetch_all_sync
from research.search.factory import get_search_provider
from research.synthesis.report_builder import build_report
from research.synthesis.summarizer import summarize_all
from research.utils.cache import PageCache
from research.utils.logger import Logger


@click.command()
@click.argument("query")
@click.option("--sources", "num_sources", default=None, type=int, help="Number of sources to gather (default from config, usually 6).")
@click.option("--output", "output_dir", default=None, help="Directory to write the report into (default: reports/).")
@click.option("--quiet", is_flag=True, default=False, help="Suppress progress output, print only the final file path.")
def main(query: str, num_sources: int, output_dir: str, quiet: bool) -> None:
    """Run one-command web research on QUERY and produce a cited Markdown report."""
    log = Logger(quiet=quiet)
    config = load_config()

    try:
        config.validate_for_search()
        config.validate_for_llm()
    except EnvironmentError as exc:
        log.error(str(exc))
        sys.exit(1)

    num_sources = num_sources or config.default_num_sources
    output_dir = output_dir or config.output_dir

    # 1. Search
    log.step(f"Searching for: {query}")
    try:
        search_provider = get_search_provider(config)
        results = search_provider.search(query, num_results=num_sources)
    except Exception as exc:
        log.error(f"Search failed: {exc}")
        sys.exit(1)

    if not results:
        log.error("No search results found. Try a different query.")
        sys.exit(1)
    log.success(f"Found {len(results)} sources")

    # 2. Fetch (with cache)
    cache = PageCache(db_path=config.cache_path)
    urls = [r.url for r in results]
    urls_to_fetch = []
    cached_html = {}
    for url in urls:
        hit = cache.get(url)
        if hit:
            cached_html[url] = hit
        else:
            urls_to_fetch.append(url)

    fetched = fetch_all_sync(urls_to_fetch, timeout=config.request_timeout) if urls_to_fetch else []
    fetched_html = {f.url: f.html for f in fetched if f.html}
    for url, html in fetched_html.items():
        cache.set(url, html)

    all_html = {**cached_html, **fetched_html}
    ok_count = len(all_html)
    log.success(f"Scraped {ok_count}/{len(urls)} pages")

    # 3. Extract + clean
    extracted_pages = []
    result_by_url = {r.url: r for r in results}
    for url, html in all_html.items():
        page = extract_content(url, html)
        if page is None:
            continue
        cleaned = clean_text(page.text)
        if not cleaned:
            continue
        result_title = result_by_url[url].title if url in result_by_url else ""
        title = page.title or result_title or url
        extracted_pages.append({"title": title, "url": url, "text": cleaned})

    if not extracted_pages:
        log.error("Could not extract usable content from any source. Try again or increase --sources.")
        sys.exit(1)

    # 4. Summarize each source
    try:
        llm = get_llm_client(config)
    except Exception as exc:
        log.error(f"Could not initialize LLM client: {exc}")
        sys.exit(1)

    log.step(f"Summarizing {len(extracted_pages)} sources")
    summaries = summarize_all(llm, query, extracted_pages)
    log.success(f"Summarized {len(summaries)} sources")

    # 5. Synthesize final report
    log.step("Synthesizing final report")
    report_body = build_report(llm, query, summaries)
    log.success("Synthesized final report")

    # 6. Write to Markdown
    filepath = write_report(query, report_body, summaries, output_dir=output_dir)
    log.success(f"Saved to: {filepath}")

    if not quiet:
        preview = report_body.strip().split("\n\n")[0]
        print("\nPreview:")
        print(preview[:500])
    else:
        print(str(filepath))


if __name__ == "__main__":
    main()
