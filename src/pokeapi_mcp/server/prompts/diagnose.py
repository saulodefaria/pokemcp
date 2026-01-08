from __future__ import annotations

from fastmcp.prompts.prompt import Message

from ..app import mcp


@mcp.prompt(
    title="Diagnose pokeapi-mcp",
    description="Reads diagnostic resources (settings + cache) and explains what the server can do.",
)
def diagnose_pokeapi_mcp() -> list[Message]:
    return [
        Message(
            "You are helping a user validate a local MCP server for PokéAPI. "
            "Be concise and practical.",
            role="system",
        ),
        Message(
            "Read these MCP resources and summarize them:\n"
            "- `pokeapi://about`\n"
            "- `pokeapi://settings`\n"
            "- `pokeapi://cache/info`\n\n"
            "Then list the available tools and suggest 2-3 quick test calls.",
            role="user",
        ),
    ]


