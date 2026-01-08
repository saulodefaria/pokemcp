from __future__ import annotations

from typing import Any

from ..app import mcp
from ..deps import settings


@mcp.resource(
    "pokeapi://settings",
    annotations={"readOnlyHint": True, "idempotentHint": True},
)
def settings_resource() -> dict[str, Any]:
    """
    Effective configuration for this MCP server (resolved env vars).
    """
    return {
        "pokeapi_base_url": settings.base_url,
        "timeout_seconds": settings.timeout_seconds,
        "max_concurrency": settings.max_concurrency,
        "cache_enabled": settings.cache_enabled,
        "cache_dir": str(settings.cache_dir),
        "cache_ttl_seconds": settings.cache_ttl_seconds,
        "user_agent": settings.user_agent,
        "env_vars": [
            "POKEAPI_BASE_URL",
            "POKEAPI_TIMEOUT_SECONDS",
            "POKEAPI_MAX_CONCURRENCY",
            "POKEAPI_CACHE_DIR",
            "POKEAPI_CACHE_TTL_SECONDS",
            "POKEAPI_CACHE_ENABLED",
            "POKEAPI_USER_AGENT",
        ],
    }


