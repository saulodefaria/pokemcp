from __future__ import annotations

import asyncio
import random
import re
from dataclasses import dataclass
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import httpx

from .cache import FileCacheTTL
from .settings import Settings


class PokeAPIError(Exception):
    pass


class PokeAPIValidationError(PokeAPIError):
    pass


class PokeAPINotFound(PokeAPIError):
    pass


@dataclass(frozen=True)
class PokeAPIHTTPError(PokeAPIError):
    status_code: int
    message: str
    url: str


_RESOURCE_RE = re.compile(r"^[a-z0-9-]+$")


def _normalize_url(url: str) -> str:
    parts = urlsplit(url)
    query_pairs = parse_qsl(parts.query, keep_blank_values=True)
    query_pairs.sort(key=lambda kv: (kv[0], kv[1]))
    query = urlencode(query_pairs)
    # Drop fragments to keep cache keys consistent
    return urlunsplit((parts.scheme, parts.netloc, parts.path, query, ""))


def _is_under_base_url(url: str, base_url: str) -> bool:
    base = base_url.rstrip("/")
    return url == base or url.startswith(base + "/")


class PokeAPIClient:
    def __init__(self, settings: Settings, cache: FileCacheTTL) -> None:
        self._settings = settings
        self._cache = cache
        self._semaphore = asyncio.Semaphore(settings.max_concurrency)
        self._client = httpx.AsyncClient(
            timeout=settings.timeout_seconds,
            headers={
                "User-Agent": settings.user_agent,
                "Accept": "application/json",
            },
            follow_redirects=True,
            limits=httpx.Limits(
                max_connections=settings.max_concurrency,
                max_keepalive_connections=settings.max_concurrency,
            ),
        )

    def _build_resource_url(self, resource: str, id_or_name: str | None = None) -> str:
        resource = resource.strip().lower()
        if not _RESOURCE_RE.match(resource):
            raise PokeAPIValidationError(f"Invalid resource: {resource!r}")

        if id_or_name is None:
            return f"{self._settings.base_url}/{resource}/"

        value = str(id_or_name).strip().lower()
        if not _RESOURCE_RE.match(value) and not value.isdigit():
            raise PokeAPIValidationError(f"Invalid id_or_name: {id_or_name!r}")

        return f"{self._settings.base_url}/{resource}/{value}/"

    async def fetch_json(self, url: str, *, params: dict[str, Any] | None = None) -> Any:
        url = str(httpx.URL(url))
        if params:
            url = str(httpx.URL(url).copy_merge_params(params))
        url = _normalize_url(url)

        cached = self._cache.get(url)
        if cached is not None:
            return cached

        max_attempts = 3
        retry_statuses = {429, 500, 502, 503, 504}

        for attempt in range(1, max_attempts + 1):
            try:
                async with self._semaphore:
                    resp = await self._client.get(url)

                if resp.status_code == 404:
                    raise PokeAPINotFound(f"Not found: {url}")

                if resp.status_code in retry_statuses and attempt < max_attempts:
                    await asyncio.sleep((0.25 * (2 ** (attempt - 1))) + random.random() * 0.25)
                    continue

                resp.raise_for_status()
                try:
                    data = resp.json()
                except ValueError as e:
                    raise PokeAPIHTTPError(
                        status_code=resp.status_code,
                        message="Response was not valid JSON",
                        url=url,
                    ) from e
                self._cache.set(url, data)
                return data
            except PokeAPINotFound:
                raise
            except PokeAPIValidationError:
                raise
            except httpx.HTTPStatusError as e:
                status = e.response.status_code
                if status == 404:
                    raise PokeAPINotFound(f"Not found: {url}") from e
                raise PokeAPIHTTPError(status_code=status, message=str(e), url=url) from e
            except (httpx.TimeoutException, httpx.NetworkError) as e:
                if attempt < max_attempts:
                    await asyncio.sleep((0.25 * (2 ** (attempt - 1))) + random.random() * 0.25)
                    continue
                raise PokeAPIHTTPError(status_code=0, message=str(e), url=url) from e

        raise PokeAPIHTTPError(status_code=0, message="Unknown error", url=url)

    async def list(self, resource: str, *, limit: int = 20, offset: int = 0) -> Any:
        url = self._build_resource_url(resource)
        params = {"limit": int(limit), "offset": int(offset)}
        return await self.fetch_json(url, params=params)

    async def get(self, resource: str, id_or_name: str) -> Any:
        url = self._build_resource_url(resource, id_or_name=id_or_name)
        return await self.fetch_json(url)

    async def fetch_url(self, url: str) -> Any:
        url = _normalize_url(str(httpx.URL(url)))
        if not _is_under_base_url(url, self._settings.base_url):
            raise PokeAPIValidationError("URL must be within POKEAPI_BASE_URL")
        return await self.fetch_json(url)

    async def close(self) -> None:
        await self._client.aclose()


