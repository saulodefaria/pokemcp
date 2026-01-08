from __future__ import annotations

from fastmcp.prompts.prompt import Message

from ..app import mcp


@mcp.prompt(
    title="Pokémon brief",
    description="Requests a compact Pokémon briefing using get_pokemon_summary.",
)
def pokemon_brief(name_or_id: str, include_evolution: bool = False, language: str = "en") -> list[Message]:
    include = ["flavor_text"]
    if include_evolution:
        include.append("evolution")

    return [
        Message(
            "You are a Pokédex assistant. Keep answers structured and compact.",
            role="system",
        ),
        Message(
            f"Use the `get_pokemon_summary` tool for `{name_or_id}` with:\n"
            f"- include: {include}\n"
            f"- language: `{language}`\n\n"
            "Explain key strengths/weaknesses from types + base stats, and include 1 short flavor line if available.",
            role="user",
        ),
    ]


