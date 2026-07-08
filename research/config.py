"""
Loads configuration and API keys from environment variables / .env file.
"""
import os
from dataclasses import dataclass, field
from pathlib import Path


def _load_dotenv(path: str = ".env") -> None:
    """Minimal .env loader so the project doesn't hard-depend on python-dotenv
    at import time (it's still listed in requirements.txt for convenience)."""
    env_path = Path(path)
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


_load_dotenv()


@dataclass
class Config:
    # NOTE: defaults use field(default_factory=...) rather than plain
    # `os.environ.get(...)` so each env var is read at *instantiation* time,
    # not once when this module is first imported. Reading at import time
    # was a real bug: env vars set later (e.g. via a freshly written .env,
    # or in tests via monkeypatch) would silently be ignored because the
    # dataclass field default had already been frozen in at import.
    anthropic_api_key: str = field(default_factory=lambda: os.environ.get("ANTHROPIC_API_KEY", ""))
    openai_api_key: str = field(default_factory=lambda: os.environ.get("OPENAI_API_KEY", ""))
    tavily_api_key: str = field(default_factory=lambda: os.environ.get("TAVILY_API_KEY", ""))
    serpapi_api_key: str = field(default_factory=lambda: os.environ.get("SERPAPI_API_KEY", ""))

    search_provider: str = field(default_factory=lambda: os.environ.get("SEARCH_PROVIDER", "duckduckgo"))
    llm_provider: str = field(default_factory=lambda: os.environ.get("LLM_PROVIDER", "anthropic"))
    llm_model: str = field(default_factory=lambda: os.environ.get("LLM_MODEL", "claude-sonnet-4-6"))

    default_num_sources: int = field(default_factory=lambda: int(os.environ.get("DEFAULT_NUM_SOURCES", "6")))
    request_timeout: int = field(default_factory=lambda: int(os.environ.get("REQUEST_TIMEOUT", "15")))
    output_dir: str = field(default_factory=lambda: os.environ.get("OUTPUT_DIR", "reports"))
    cache_path: str = field(default_factory=lambda: os.environ.get("CACHE_PATH", ".research_cache.sqlite3"))

    def validate_for_llm(self) -> None:
        if self.llm_provider == "anthropic" and not self.anthropic_api_key:
            raise EnvironmentError(
                "ANTHROPIC_API_KEY is not set. Add it to your .env file "
                "(see .env.example)."
            )
        if self.llm_provider == "openai" and not self.openai_api_key:
            raise EnvironmentError(
                "OPENAI_API_KEY is not set but LLM_PROVIDER=openai. "
                "Add it to your .env file (see .env.example)."
            )

    def validate_for_search(self) -> None:
        if self.search_provider == "tavily" and not self.tavily_api_key:
            raise EnvironmentError(
                "TAVILY_API_KEY is not set but SEARCH_PROVIDER=tavily. "
                "Add it to .env or switch SEARCH_PROVIDER to 'duckduckgo'."
            )
        if self.search_provider == "serpapi" and not self.serpapi_api_key:
            raise EnvironmentError(
                "SERPAPI_API_KEY is not set but SEARCH_PROVIDER=serpapi. "
                "Add it to .env or switch SEARCH_PROVIDER to 'duckduckgo'."
            )


def load_config() -> Config:
    # Re-run the .env loader each time load_config() is called so a .env
    # file written/edited after the process started (or a fresh CLI
    # invocation) is always picked up.
    _load_dotenv()
    return Config()
