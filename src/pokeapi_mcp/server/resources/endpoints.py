from __future__ import annotations

from typing import Any

from ..app import mcp
from ..deps import settings


@mcp.resource(
    "pokeapi://endpoints",
    annotations={"readOnlyHint": True, "idempotentHint": True},
)
def endpoints() -> dict[str, Any]:
    """
    Curated list of common PokéAPI v2 endpoints and example calls.
    """
    common_resources = [
        "pokemon",
        "pokemon-species",
        "type",
        "move",
        "ability",
        "item",
        "evolution-chain",
        "generation",
        "pokedex",
        "version",
        "version-group",
        "location",
        "region",
    ]

    return {
        "base_url": settings.base_url,
        "resources": common_resources,
        "examples": [
            {"tool": "pokeapi_list", "args": {"resource": "pokemon", "limit": 20, "offset": 0}},
            {"tool": "pokeapi_get", "args": {"resource": "pokemon", "id_or_name": "pikachu"}},
            {"tool": "pokeapi_get", "args": {"resource": "type", "id_or_name": "fire"}},
        ],
    }


