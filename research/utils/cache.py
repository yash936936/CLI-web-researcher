"""
Lightweight SQLite cache keyed by URL, so re-running similar queries
doesn't re-scrape unchanged pages within the TTL window.
"""
import hashlib
import sqlite3
import time
from pathlib import Path
from typing import Optional


class PageCache:
    def __init__(self, db_path: str = ".research_cache.sqlite3", ttl_seconds: int = 60 * 60 * 24):
        self.db_path = db_path
        self.ttl_seconds = ttl_seconds
        self._ensure_schema()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _ensure_schema(self) -> None:
        parent_dir = Path(self.db_path).parent
        if str(parent_dir) not in ("", "."):
            parent_dir.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS page_cache (
                    url_hash TEXT PRIMARY KEY,
                    url TEXT NOT NULL,
                    html TEXT,
                    fetched_at REAL NOT NULL
                )
                """
            )
            conn.commit()

    @staticmethod
    def _hash_url(url: str) -> str:
        return hashlib.sha256(url.encode("utf-8")).hexdigest()

    def get(self, url: str) -> Optional[str]:
        url_hash = self._hash_url(url)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT html, fetched_at FROM page_cache WHERE url_hash = ?",
                (url_hash,),
            ).fetchone()
        if not row:
            return None
        html, fetched_at = row
        if time.time() - fetched_at > self.ttl_seconds:
            return None
        return html

    def set(self, url: str, html: str) -> None:
        url_hash = self._hash_url(url)
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO page_cache (url_hash, url, html, fetched_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(url_hash) DO UPDATE SET
                    html=excluded.html, fetched_at=excluded.fetched_at
                """,
                (url_hash, url, html, time.time()),
            )
            conn.commit()
