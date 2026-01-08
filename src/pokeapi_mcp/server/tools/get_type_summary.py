from __future__ import annotations

from typing import Any

from ..app import mcp
from ..deps import client
from ..responses import err, ok
from ..utils import simplify_damage_relations
from ...pokeapi_client import PokeAPIHTTPError, PokeAPINotFound, PokeAPIValidationError


@mcp.tool
async def get_type_summary(name_or_id: str) -> dict[str, Any]:
    """
    Simplified damage relations for a Pokémon type.
    """
    try:
        typ = await client.get("type", name_or_id)
        return ok(
            {
                "id": typ.get("id"),
                "name": typ.get("name"),
                "damage_relations": simplify_damage_relations(typ.get("damage_relations")),
            }
        )
    except PokeAPINotFound as e:
        return err(error_type="not_found", message=str(e))
    except PokeAPIValidationError as e:
        return err(error_type="validation", message=str(e))
    except PokeAPIHTTPError as e:
        return err(error_type="http_error", message=e.message, url=e.url, status_code=e.status_code)


