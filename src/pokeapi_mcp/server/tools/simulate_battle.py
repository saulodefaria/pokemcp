from __future__ import annotations

from typing import Any

from ..app import mcp
from ..deps import client
from ..responses import err, ok
from ..utils import pokemon_stats, pokemon_types, simplify_damage_relations
from ...pokeapi_client import PokeAPIHTTPError, PokeAPINotFound, PokeAPIValidationError


async def _calculate_type_effectiveness(attacker_types: list[str], defender_types: list[str]) -> float:
    """
    Calculate type effectiveness multiplier when attacker_types attack defender_types.
    Returns a multiplier (0.0, 0.25, 0.5, 1.0, 2.0, or 4.0).

    For dual-type defenders, effectiveness is multiplied (e.g., Fire vs Grass/Water = 2x * 0.5x = 1x).
    For dual-type attackers, we take the maximum effectiveness (assuming they use their best type).
    """
    if not attacker_types or not defender_types:
        return 1.0

    # Calculate effectiveness for each attacker type, then take the maximum
    # (assuming the attacker will use their most effective type)
    max_multiplier = 0.0

    for attacker_type in attacker_types:
        type_data = await client.get("type", attacker_type)
        damage_relations = simplify_damage_relations(type_data.get("damage_relations"))

        # Start with 1.0 and multiply by effectiveness against each defender type
        type_multiplier = 1.0
        for defender_type in defender_types:
            # Check no damage first
            if defender_type in damage_relations.get("no_damage_to", []):
                type_multiplier *= 0.0
            elif defender_type in damage_relations.get("double_damage_to", []):
                type_multiplier *= 2.0
            elif defender_type in damage_relations.get("half_damage_to", []):
                type_multiplier *= 0.5

        max_multiplier = max(max_multiplier, type_multiplier)

    # Note: 0.0 is a valid result (immunity).
    return max_multiplier


async def _calculate_battle_score(pokemon_data: dict[str, Any], opponent_types: list[str]) -> float:
    """
    Calculate a battle score for a Pokémon considering stats and type effectiveness.
    Higher score = better chance of winning.
    """
    stats = pokemon_stats(pokemon_data)
    pokemon_types_list = pokemon_types(pokemon_data)

    # Calculate type effectiveness (how much damage this Pokémon deals to opponent)
    offense_multiplier = await _calculate_type_effectiveness(pokemon_types_list, opponent_types)

    # Calculate type resistance (how much damage this Pokémon takes from opponent)
    defense_multiplier = await _calculate_type_effectiveness(opponent_types, pokemon_types_list)
    # Invert defense multiplier (higher = better defense)
    defense_multiplier = 1.0 / defense_multiplier if defense_multiplier > 0 else 999.0

    # Battle score formula:
    # - HP: survivability
    # - Attack/Special Attack: damage output (weighted by type effectiveness)
    # - Defense/Special Defense: damage reduction (weighted by type resistance)
    # - Speed: determines who attacks first (important for finishing blows)
    hp = stats.get("hp", 0)
    attack = stats.get("attack", 0)
    defense = stats.get("defense", 0)
    special_attack = stats.get("special-attack", 0)
    special_defense = stats.get("special-defense", 0)
    speed = stats.get("speed", 0)

    offensive_power = (attack + special_attack) * offense_multiplier
    defensive_power = (defense + special_defense) * defense_multiplier

    speed_bonus = 1.0 + (speed / 1000.0)  # Small speed bonus
    return hp * offensive_power * defensive_power * speed_bonus


@mcp.tool
async def simulate_battle(pokemon1: str, pokemon2: str) -> dict[str, Any]:
    """
    Simulate a battle between two Pokémon and predict the winner.
    Considers base stats, type effectiveness, and type resistances.
    """
    try:
        p1_data = await client.get("pokemon", pokemon1)
        p2_data = await client.get("pokemon", pokemon2)

        p1_types = pokemon_types(p1_data)
        p2_types = pokemon_types(p2_data)

        p1_score = await _calculate_battle_score(p1_data, p2_types)
        p2_score = await _calculate_battle_score(p2_data, p1_types)

        p1_vs_p2_effectiveness = await _calculate_type_effectiveness(p1_types, p2_types)
        p2_vs_p1_effectiveness = await _calculate_type_effectiveness(p2_types, p1_types)

        winner = pokemon1 if p1_score > p2_score else pokemon2 if p2_score > p1_score else None
        winner_name = winner or "tie"

        total_score = p1_score + p2_score
        p1_win_probability = (p1_score / total_score * 100) if total_score > 0 else 50.0
        p2_win_probability = (p2_score / total_score * 100) if total_score > 0 else 50.0

        return ok(
            {
                "pokemon1": {
                    "name": p1_data.get("name"),
                    "id": p1_data.get("id"),
                    "types": p1_types,
                    "stats": pokemon_stats(p1_data),
                    "battle_score": round(p1_score, 2),
                    "win_probability": round(p1_win_probability, 1),
                },
                "pokemon2": {
                    "name": p2_data.get("name"),
                    "id": p2_data.get("id"),
                    "types": p2_types,
                    "stats": pokemon_stats(p2_data),
                    "battle_score": round(p2_score, 2),
                    "win_probability": round(p2_win_probability, 1),
                },
                "type_effectiveness": {
                    "pokemon1_vs_pokemon2": round(p1_vs_p2_effectiveness, 2),
                    "pokemon2_vs_pokemon1": round(p2_vs_p1_effectiveness, 2),
                },
                "winner": winner_name,
                "analysis": {
                    "pokemon1_advantages": (
                        "Higher battle score"
                        if p1_score > p2_score
                        else "Lower battle score" if p1_score < p2_score else "Equal battle score"
                    ),
                    "pokemon2_advantages": (
                        "Higher battle score"
                        if p2_score > p1_score
                        else "Lower battle score" if p2_score < p1_score else "Equal battle score"
                    ),
                    "type_matchup_note": (
                        f"{pokemon1} deals {p1_vs_p2_effectiveness}x damage to {pokemon2}. "
                        f"{pokemon2} deals {p2_vs_p1_effectiveness}x damage to {pokemon1}."
                    ),
                },
            }
        )
    except PokeAPINotFound as e:
        return err(error_type="not_found", message=str(e))
    except PokeAPIValidationError as e:
        return err(error_type="validation", message=str(e))
    except PokeAPIHTTPError as e:
        return err(error_type="http_error", message=e.message, url=e.url, status_code=e.status_code)


