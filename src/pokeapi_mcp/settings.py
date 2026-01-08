from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _env_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    raw = raw.strip().lower()
    return raw in {"1", "true", "yes", "y", "on"}


def _env_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def _env_float(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        return float(raw)
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    base_url: str
    timeout_seconds: float
    max_concurrency: int
    cache_dir: Path
    cache_ttl_seconds: int
    cache_enabled: bool
    user_agent: str

    @classmethod
    def from_env(cls) -> "Settings":
        base_url = os.getenv("POKEAPI_BASE_URL", "https://pokeapi.co/api/v2").rstrip("/")
        timeout_seconds = _env_float("POKEAPI_TIMEOUT_SECONDS", 20.0)
        max_concurrency = max(1, _env_int("POKEAPI_MAX_CONCURRENCY", 4))

        cache_dir = Path(os.getenv("POKEAPI_CACHE_DIR", "~/.cache/pokeapi-mcp")).expanduser()
        cache_ttl_seconds = max(0, _env_int("POKEAPI_CACHE_TTL_SECONDS", 60 * 60 * 24 * 30))  # 30 days
        cache_enabled = _env_bool("POKEAPI_CACHE_ENABLED", True)

        user_agent = os.getenv(
            "POKEAPI_USER_AGENT",
            "pokeapi-mcp/0.1.0 (+https://pokeapi.co/docs/v2)",
        )

        return cls(
            base_url=base_url,
            timeout_seconds=timeout_seconds,
            max_concurrency=max_concurrency,
            cache_dir=cache_dir,
            cache_ttl_seconds=cache_ttl_seconds,
            cache_enabled=cache_enabled,
            user_agent=user_agent,
        )


