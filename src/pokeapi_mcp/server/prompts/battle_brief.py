from __future__ import annotations

from fastmcp.prompts.prompt import Message

from ..app import mcp


@mcp.prompt(
    title="Battle brief",
    description="Simulates a simple battle and explains why one Pokémon is favored (heuristic).",
)
def battle_brief(pokemon1: str, pokemon2: str) -> list[Message]:
    return [
        Message(
            "You are a battle analyst. Be explicit that this is a heuristic (base stats + type effectiveness).",
            role="system",
        ),
        Message(
            f"Use `simulate_battle` for `{pokemon1}` vs `{pokemon2}`.\n"
            "Summarize the winner, win probabilities, and the key type matchup multipliers.",
            role="user",
        ),
    ]


