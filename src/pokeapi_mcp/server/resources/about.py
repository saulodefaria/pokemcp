from __future__ import annotations

from typing import Any

from ..app import mcp
from ..deps import settings


@mcp.resource(
    "pokeapi://about",
    annotations={"readOnlyHint": True, "idempotentHint": True},
)
def about() -> dict[str, Any]:
    """
    Basic information about this MCP server.
    """
    return {
        "name": "pokeapi-mcp",
        "description": "Local MCP server for PokéAPI v2 (FastMCP)",
        "docs": {
            "pokeapi_v2": "https://pokeapi.co/docs/v2",
            "fastmcp": "https://github.com/jlowin/fastmcp",
        },
        "pokeapi_base_url": settings.base_url,
    }


