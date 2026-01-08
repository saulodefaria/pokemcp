from __future__ import annotations

from typing import Any

from ..app import mcp
from ..deps import client
from ..responses import err, ok
from ..utils import clean_flavor_text, pick_localized
from ...pokeapi_client import PokeAPIHTTPError, PokeAPINotFound, PokeAPIValidationError


@mcp.tool
async def get_move_summary(name_or_id: str, language: str = "en") -> dict[str, Any]:
    """
    LLM-friendly summary of a move.
    """
    try:
        move = await client.get("move", name_or_id)
        effect_entry = pick_localized(move.get("effect_entries"), language=language)
        flavor_entry = pick_localized(move.get("flavor_text_entries"), language=language)

        effect: str | None = None
        short_effect: str | None = None
        if effect_entry:
            effect = effect_entry.get("effect")
            short_effect = effect_entry.get("short_effect")

        flavor_text: str | None = None
        if flavor_entry and isinstance(flavor_entry.get("flavor_text"), str):
            flavor_text = clean_flavor_text(flavor_entry["flavor_text"])

        return ok(
            {
                "id": move.get("id"),
                "name": move.get("name"),
                "type": ((move.get("type") or {}).get("name")),
                "damage_class": ((move.get("damage_class") or {}).get("name")),
                "accuracy": move.get("accuracy"),
                "power": move.get("power"),
                "pp": move.get("pp"),
                "priority": move.get("priority"),
                "effect": effect,
                "short_effect": short_effect,
                "flavor_text": flavor_text,
                "language": language,
            }
        )
    except PokeAPINotFound as e:
        return err(error_type="not_found", message=str(e))
    except PokeAPIValidationError as e:
        return err(error_type="validation", message=str(e))
    except PokeAPIHTTPError as e:
        return err(error_type="http_error", message=e.message, url=e.url, status_code=e.status_code)


