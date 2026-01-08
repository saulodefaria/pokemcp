from __future__ import annotations

from typing import Any

from ..app import mcp
from ..deps import client
from ..responses import err, ok
from ..utils import clean_flavor_text, fetch_evolution_chain_for_species, pick_localized, pokemon_types
from ...pokeapi_client import PokeAPIHTTPError, PokeAPINotFound, PokeAPIValidationError


@mcp.tool
async def get_pokemon_summary(name_or_id: str, include: list[str] | None = None, language: str = "en") -> dict[str, Any]:
    """
    LLM-friendly summary of a Pokémon (pokemon + pokemon-species), with optional evolution chain.

    include options:
    - "evolution": include simplified evolution chain (extra call)
    - "flavor_text": include localized flavor text (default)
    """
    include = include or ["flavor_text"]
    include_set = {s.strip().lower() for s in include if isinstance(s, str)}

    try:
        pokemon = await client.get("pokemon", name_or_id)
        species = await client.get("pokemon-species", name_or_id)

        types_sorted = pokemon_types(pokemon)

        abilities_sorted = sorted(
            (
                {
                    "name": ((a.get("ability") or {}).get("name")),
                    "is_hidden": a.get("is_hidden"),
                    "slot": a.get("slot"),
                }
                for a in (pokemon.get("abilities") or [])
            ),
            key=lambda x: (x.get("slot") or 0),
        )

        stats: dict[str, Any] = {}
        for s in pokemon.get("stats") or []:
            stat_name = ((s.get("stat") or {}).get("name") or "").strip()
            if stat_name:
                stats[stat_name] = {"base_stat": s.get("base_stat"), "effort": s.get("effort")}

        sprites = pokemon.get("sprites") or {}
        other = sprites.get("other") or {}
        official = (other.get("official-artwork") or {}) if isinstance(other, dict) else {}

        flavor_text: str | None = None
        if "flavor_text" in include_set:
            entry = pick_localized(species.get("flavor_text_entries"), language=language)
            if entry and isinstance(entry.get("flavor_text"), str):
                flavor_text = clean_flavor_text(entry["flavor_text"])

        evo: dict[str, Any] | None = None
        if "evolution" in include_set:
            evo = await fetch_evolution_chain_for_species(species)

        return ok(
            {
                "id": pokemon.get("id"),
                "name": pokemon.get("name"),
                "height": pokemon.get("height"),
                "weight": pokemon.get("weight"),
                "types": types_sorted,
                "abilities": abilities_sorted,
                "stats": stats,
                "sprites": {
                    "front_default": sprites.get("front_default"),
                    "front_shiny": sprites.get("front_shiny"),
                    "official_artwork": official.get("front_default") if isinstance(official, dict) else None,
                },
                "species": {
                    "name": species.get("name"),
                    "color": ((species.get("color") or {}).get("name")),
                    "habitat": ((species.get("habitat") or {}).get("name")) if species.get("habitat") else None,
                    "shape": ((species.get("shape") or {}).get("name")) if species.get("shape") else None,
                    "is_legendary": species.get("is_legendary"),
                    "is_mythical": species.get("is_mythical"),
                },
                "flavor_text": flavor_text,
                "evolution_chain": evo,
                "language": language,
            }
        )
    except PokeAPINotFound as e:
        return err(error_type="not_found", message=str(e))
    except PokeAPIValidationError as e:
        return err(error_type="validation", message=str(e))
    except PokeAPIHTTPError as e:
        return err(error_type="http_error", message=e.message, url=e.url, status_code=e.status_code)


