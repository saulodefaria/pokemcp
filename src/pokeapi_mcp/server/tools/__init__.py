"""
Tool modules are imported for registration side-effects via `@mcp.tool`.
Each tool lives in its own file for easier maintenance.
"""

from __future__ import annotations

# Generic tools
from .pokeapi_endpoints import pokeapi_endpoints  # noqa: F401
from .pokeapi_fetch_url import pokeapi_fetch_url  # noqa: F401
from .pokeapi_get import pokeapi_get  # noqa: F401
from .pokeapi_list import pokeapi_list  # noqa: F401

# Opinionated tools
from .compare_pokemon import compare_pokemon  # noqa: F401
from .get_move_summary import get_move_summary  # noqa: F401
from .get_pokemon_evolution_chain import get_pokemon_evolution_chain  # noqa: F401
from .get_pokemon_summary import get_pokemon_summary  # noqa: F401
from .get_type_summary import get_type_summary  # noqa: F401
from .simulate_battle import simulate_battle  # noqa: F401
