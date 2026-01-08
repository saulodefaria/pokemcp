from __future__ import annotations

from fastmcp.prompts.prompt import Message

from ..app import mcp


@mcp.prompt(
    title="Type matchup brief",
    description="Explains a Pokémon type's offensive/defensive matchups using get_type_summary.",
)
def type_brief(type_name: str) -> list[Message]:
    return [
        Message(
            "You are explaining type matchups. Keep it readable and actionable.",
            role="system",
        ),
        Message(
            f"Use `get_type_summary` for `{type_name}` and summarize:\n"
            "- what it is strong against (double_damage_to)\n"
            "- what resists it (half_damage_to/no_damage_to)\n"
            "- what it is weak to (double_damage_from)\n"
            "- what it resists (half_damage_from/no_damage_from)\n",
            role="user",
        ),
    ]


