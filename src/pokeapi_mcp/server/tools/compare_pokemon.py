from __future__ import annotations

from typing import Any

from ..app import mcp
from ..deps import client
from ..responses import err, ok
from ..utils import pokemon_stats, pokemon_types
from ...pokeapi_client import PokeAPIHTTPError, PokeAPINotFound, PokeAPIValidationError


@mcp.tool
async def compare_pokemon(a: str, b: str) -> dict[str, Any]:
    """
    Compare two Pokémon by basic stats, types, and abilities.
    """
    try:
        pa = await client.get("pokemon", a)
        pb = await client.get("pokemon", b)

        sa = pokemon_stats(pa)
        sb = pokemon_stats(pb)

        all_stats = sorted(set(sa.keys()) | set(sb.keys()))
        stat_diff = {k: (sb.get(k, 0) - sa.get(k, 0)) for k in all_stats}

        ta = pokemon_types(pa)
        tb = pokemon_types(pb)

        def _abilities(p: dict[str, Any]) -> list[str]:
            names: list[str] = []
            for a2 in p.get("abilities") or []:
                name = ((a2.get("ability") or {}).get("name") or "").strip()
                if name:
                    names.append(name)
            return sorted(set(names))

        aa = _abilities(pa)
        ab = _abilities(pb)

        return ok(
            {
                "a": {"name": pa.get("name"), "id": pa.get("id"), "types": ta, "stats": sa, "abilities": aa},
                "b": {"name": pb.get("name"), "id": pb.get("id"), "types": tb, "stats": sb, "abilities": ab},
                "stats_diff_b_minus_a": stat_diff,
                "type_overlap": {
                    "shared": sorted(set(ta) & set(tb)),
                    "a_only": sorted(set(ta) - set(tb)),
                    "b_only": sorted(set(tb) - set(ta)),
                },
                "ability_overlap": {
                    "shared": sorted(set(aa) & set(ab)),
                    "a_only": sorted(set(aa) - set(ab)),
                    "b_only": sorted(set(ab) - set(aa)),
                },
            }
        )
    except PokeAPINotFound as e:
        return err(error_type="not_found", message=str(e))
    except PokeAPIValidationError as e:
        return err(error_type="validation", message=str(e))
    except PokeAPIHTTPError as e:
        return err(error_type="http_error", message=e.message, url=e.url, status_code=e.status_code)


