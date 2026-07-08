"""
Concurrent async fetching of raw HTML for a list of URLs, with timeout
and basic retry handling.
"""
import asyncio
from dataclasses import dataclass
from typing import List, Optional

import httpx

USER_AGENT = (
    "Mozilla/5.0 (compatible; OneCommandWebResearcher/1.0; "
    "+https://github.com/yash936936/one-command-web-researcher)"
)


@dataclass
class FetchResult:
    url: str
    html: Optional[str]
    status_code: Optional[int]
    error: Optional[str] = None


async def _fetch_one(client: httpx.AsyncClient, url: str, retries: int = 1) -> FetchResult:
    last_error = None
    for attempt in range(retries + 1):
        try:
            response = await client.get(url, headers={"User-Agent": USER_AGENT}, follow_redirects=True)
            if response.status_code >= 400:
                last_error = f"HTTP {response.status_code}"
                continue
            return FetchResult(url=url, html=response.text, status_code=response.status_code)
        except httpx.HTTPError as exc:
            last_error = str(exc)
            await asyncio.sleep(0.5 * (attempt + 1))
    return FetchResult(url=url, html=None, status_code=None, error=last_error)


async def fetch_all(urls: List[str], timeout: int = 15) -> List[FetchResult]:
    """Fetch every URL concurrently. Individual failures don't stop the batch --
    they come back as FetchResult objects with `error` set, so callers can
    decide what to do with partial results."""
    limits = httpx.Limits(max_connections=10, max_keepalive_connections=5)
    async with httpx.AsyncClient(timeout=timeout, limits=limits) as client:
        tasks = [_fetch_one(client, url) for url in urls]
        return await asyncio.gather(*tasks)


def fetch_all_sync(urls: List[str], timeout: int = 15) -> List[FetchResult]:
    """Sync wrapper so non-async callers (like the CLI) can use this cleanly."""
    return asyncio.run(fetch_all(urls, timeout=timeout))
