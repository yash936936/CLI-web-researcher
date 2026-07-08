"""
Lightweight logger with simple ✓ / ✗ style terminal output so the CLI
feels responsive without needing a full logging framework config.
"""
import sys


class Logger:
    def __init__(self, quiet: bool = False):
        self.quiet = quiet

    def step(self, message: str) -> None:
        if not self.quiet:
            print(f"→ {message}")

    def success(self, message: str) -> None:
        if not self.quiet:
            print(f"✓ {message}")

    def warn(self, message: str) -> None:
        if not self.quiet:
            print(f"! {message}", file=sys.stderr)

    def error(self, message: str) -> None:
        print(f"✗ {message}", file=sys.stderr)
