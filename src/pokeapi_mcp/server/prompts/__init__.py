"""
Prompts are reusable prompt templates exposed via MCP.
They return messages that clients can insert into chat.
"""

from __future__ import annotations

from .diagnose import diagnose_pokeapi_mcp  # noqa: F401
from .pokemon_brief import pokemon_brief  # noqa: F401
from .battle_brief import battle_brief  # noqa: F401
from .type_brief import type_brief  # noqa: F401


