from __future__ import annotations

from typing import Any

from .deps import client


def clean_flavor_text(text: str) -> str:
    # PokéAPI flavor text often contains newlines/form-feed characters.
    return " ".join(text.replace("\f", " ").replace("\n", " ").split())


def pick_localized(entries: list[dict[str, Any]] | None, *, language: str) -> dict[str, Any] | None:
    if not entries:
        return None
    for entry in entries:
        lang = (entry.get("language") or {}).get("name")
        if lang == language:
            return entry
    return None


def simplify_named_resource_list(items: list[dict[str, Any]] | None) -> list[str]:
    if not items:
        return []
    names: list[str] = []
    for item in items:
        name = (item.get("name") or "").strip()
        if name:
            names.append(name)
    return names


def simplify_damage_relations(damage_relations: dict[str, Any] | None) -> dict[str, list[str]]:
    if not isinstance(damage_relations, dict):
        return {}
    keys = [
        "double_damage_from",
        "double_damage_to",
        "half_damage_from",
        "half_damage_to",
        "no_damage_from",
        "no_damage_to",
    ]
    out: dict[str, list[str]] = {}
    for k in keys:
        out[k] = simplify_named_resource_list(damage_relations.get(k))
    return out


def simplify_evolution_node(node: dict[str, Any]) -> dict[str, Any]:
    species_name = ((node.get("species") or {}).get("name") or "").strip()
    evolves_to = node.get("evolves_to") or []
    details = node.get("evolution_details") or []

    simplified_details: list[dict[str, Any]] = []
    for d in details:
        simplified_details.append(
            {
                "trigger": ((d.get("trigger") or {}).get("name")),
                "min_level": d.get("min_level"),
                "item": ((d.get("item") or {}).get("name")),
                "min_happiness": d.get("min_happiness"),
                "min_affection": d.get("min_affection"),
                "min_beauty": d.get("min_beauty"),
                "time_of_day": d.get("time_of_day"),
                "known_move": ((d.get("known_move") or {}).get("name")),
                "known_move_type": ((d.get("known_move_type") or {}).get("name")),
                "location": ((d.get("location") or {}).get("name")),
                "held_item": ((d.get("held_item") or {}).get("name")),
                "needs_overworld_rain": d.get("needs_overworld_rain"),
                "turn_upside_down": d.get("turn_upside_down"),
                "gender": d.get("gender"),
            }
        )

    return {
        "species": species_name,
        "evolution_details": simplified_details,
        "evolves_to": [simplify_evolution_node(child) for child in evolves_to],
    }


async def fetch_evolution_chain_for_species(species: dict[str, Any]) -> dict[str, Any] | None:
    evo_chain = species.get("evolution_chain") or {}
    evo_url = evo_chain.get("url")
    if not evo_url:
        return None

    evo_json = await client.fetch_url(str(evo_url))
    chain = evo_json.get("chain") or {}
    return {
        "id": evo_json.get("id"),
        "baby_trigger_item": ((evo_json.get("baby_trigger_item") or {}).get("name")),
        "chain": simplify_evolution_node(chain),
    }


def pokemon_types(pokemon_data: dict[str, Any]) -> list[str]:
    types = [
        (t.get("slot"), ((t.get("type") or {}).get("name")))
        for t in (pokemon_data.get("types") or [])
    ]
    return [name for _, name in sorted(types, key=lambda x: (x[0] or 0)) if name]


def pokemon_stats(pokemon_data: dict[str, Any]) -> dict[str, int]:
    out: dict[str, int] = {}
    for s in pokemon_data.get("stats") or []:
        name = ((s.get("stat") or {}).get("name") or "").strip()
        if name and isinstance(s.get("base_stat"), int):
            out[name] = s["base_stat"]
    return out


