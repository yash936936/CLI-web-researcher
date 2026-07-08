"""
Minimal token-bucket-style rate limiter to avoid hammering search APIs
or target sites too fast.
"""
import threading
import time


class RateLimiter:
    def __init__(self, min_interval_seconds: float = 0.3):
        self.min_interval = min_interval_seconds
        self._lock = threading.Lock()
        self._last_call = 0.0

    def wait(self) -> None:
        with self._lock:
            now = time.monotonic()
            elapsed = now - self._last_call
            if elapsed < self.min_interval:
                time.sleep(self.min_interval - elapsed)
            self._last_call = time.monotonic()
