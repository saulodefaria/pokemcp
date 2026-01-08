"""
Resources expose read-only data to MCP clients.
These are typically used for static or diagnostic information.
"""

from __future__ import annotations

from .about import about  # noqa: F401
from .cache_info import cache_info  # noqa: F401
from .endpoints import endpoints  # noqa: F401
from .settings_resource import settings_resource  # noqa: F401


