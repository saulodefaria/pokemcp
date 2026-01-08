from __future__ import annotations

from typing import Any

from ..app import mcp
from ..deps import settings


@mcp.resource(
    "pokeapi://cache/info",
    annotations={"readOnlyHint": True},
)
def cache_info() -> dict[str, Any]:
    """
    Cache metadata and directory stats.
    """
    cache_dir = settings.cache_dir
    json_count = 0
    total_bytes = 0

    try:
        if cache_dir.exists() and cache_dir.is_dir():
            for p in cache_dir.glob("*.json"):
                json_count += 1
                try:
                    total_bytes += p.stat().st_size
                except OSError:
                    continue
    except OSError:
        pass

    return {
        "cache_enabled": settings.cache_enabled,
        "cache_ttl_seconds": settings.cache_ttl_seconds,
        "cache_dir": str(cache_dir),
        "cache_files_json": json_count,
        "cache_total_bytes": total_bytes,
        "note": "Cache files are written after successful GET requests.",
    }


