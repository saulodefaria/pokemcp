from __future__ import annotations

from typing import Any

from ..app import mcp
from ..deps import client
from ..responses import err, ok
from ...pokeapi_client import PokeAPIHTTPError, PokeAPINotFound, PokeAPIValidationError


@mcp.tool
async def pokeapi_fetch_url(url: str) -> dict[str, Any]:
    """
    Fetch a full URL returned by PokéAPI. The URL must be within POKEAPI_BASE_URL.
    """
    try:
        data = await client.fetch_url(url)
        return ok(data)
    except PokeAPINotFound as e:
        return err(error_type="not_found", message=str(e), url=url)
    except PokeAPIValidationError as e:
        return err(error_type="validation", message=str(e), url=url)
    except PokeAPIHTTPError as e:
        return err(error_type="http_error", message=e.message, url=e.url, status_code=e.status_code)


