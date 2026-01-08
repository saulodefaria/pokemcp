from __future__ import annotations

from ..cache import FileCacheTTL
from ..pokeapi_client import PokeAPIClient
from ..settings import Settings

settings = Settings.from_env()
cache = FileCacheTTL(
    cache_dir=settings.cache_dir,
    ttl_seconds=settings.cache_ttl_seconds,
    enabled=settings.cache_enabled,
)
client = PokeAPIClient(settings=settings, cache=cache)


