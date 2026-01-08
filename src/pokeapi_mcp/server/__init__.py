from __future__ import annotations

from .app import mcp
from .deps import cache, client, settings
from . import tools as _tools  # noqa: F401  # register tools via import side-effects
from . import resources as _resources  # noqa: F401  # register resources via import side-effects
from . import prompts as _prompts  # noqa: F401  # register prompts via import side-effects

__all__ = ["mcp", "settings", "cache", "client"]


