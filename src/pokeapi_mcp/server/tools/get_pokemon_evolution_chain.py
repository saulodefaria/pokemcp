from __future__ import annotations

from typing import Any

from ..app import mcp
from ..deps import client
from ..responses import err, ok
from ..utils import fetch_evolution_chain_for_species
from ...pokeapi_client import PokeAPIHTTPError, PokeAPINotFound, PokeAPIValidationError


@mcp.tool
async def get_pokemon_evolution_chain(name_or_id: str) -> dict[str, Any]:
    """
    Fetch and simplify a Pokémon's evolution chain.

    Uses: /pokemon-species/{id|name} then species.evolution_chain.url
    """
    try:
        species = await client.get("pokemon-species", name_or_id)
        evo = await fetch_evolution_chain_for_species(species)
        return ok(
            {
                "pokemon_species": species.get("name"),
                "evolution_chain": evo,
            }
        )
    except PokeAPINotFound as e:
        return err(error_type="not_found", message=str(e))
    except PokeAPIValidationError as e:
        return err(error_type="validation", message=str(e))
    except PokeAPIHTTPError as e:
        return err(error_type="http_error", message=e.message, url=e.url, status_code=e.status_code)


