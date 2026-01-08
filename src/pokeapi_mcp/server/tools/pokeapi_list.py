from __future__ import annotations

from typing import Any

from ..app import mcp
from ..deps import client
from ..responses import err, ok
from ...pokeapi_client import PokeAPIHTTPError, PokeAPINotFound, PokeAPIValidationError


@mcp.tool
async def pokeapi_list(resource: str, limit: int = 20, offset: int = 0) -> dict[str, Any]:
    """
    List resources from PokéAPI v2 with pagination.

    Example: resource="pokemon" returns GET /pokemon/?limit=20&offset=0
    """
    try:
        data = await client.list(resource, limit=limit, offset=offset)
        return ok(data)
    except PokeAPINotFound as e:
        return err(error_type="not_found", message=str(e))
    except PokeAPIValidationError as e:
        return err(error_type="validation", message=str(e))
    except PokeAPIHTTPError as e:
        return err(error_type="http_error", message=e.message, url=e.url, status_code=e.status_code)


