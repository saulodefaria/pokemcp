from __future__ import annotations

from typing import Any

from ..app import mcp
from ..deps import client
from ..responses import err, ok
from ...pokeapi_client import PokeAPIHTTPError, PokeAPINotFound, PokeAPIValidationError


@mcp.tool
async def pokeapi_get(resource: str, id_or_name: str) -> dict[str, Any]:
    """
    Get a single resource by ID or name from PokéAPI v2.

    Example: resource="pokemon", id_or_name="pikachu" returns GET /pokemon/pikachu/
    """
    try:
        data = await client.get(resource, id_or_name)
        return ok(data)
    except PokeAPINotFound as e:
        return err(error_type="not_found", message=str(e))
    except PokeAPIValidationError as e:
        return err(error_type="validation", message=str(e))
    except PokeAPIHTTPError as e:
        return err(error_type="http_error", message=e.message, url=e.url, status_code=e.status_code)


