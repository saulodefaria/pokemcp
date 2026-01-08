from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any


class FileCacheTTL:
    def __init__(self, cache_dir: Path, ttl_seconds: int, enabled: bool = True) -> None:
        self.cache_dir = cache_dir
        self.ttl_seconds = ttl_seconds
        self.enabled = enabled

    def _path_for_key(self, key: str) -> Path:
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
        return self.cache_dir / f"{digest}.json"

    def get(self, key: str) -> Any | None:
        if not self.enabled or self.ttl_seconds == 0:
            return None

        path = self._path_for_key(key)
        try:
            raw = path.read_text(encoding="utf-8")
            payload = json.loads(raw)
        except FileNotFoundError:
            return None
        except Exception:
            return None

        fetched_at = payload.get("fetched_at")
        if not isinstance(fetched_at, (int, float)):
            return None

        if (time.time() - float(fetched_at)) > float(self.ttl_seconds):
            return None

        return payload.get("json")

    def set(self, key: str, value: Any) -> None:
        if not self.enabled or self.ttl_seconds == 0:
            return

        self.cache_dir.mkdir(parents=True, exist_ok=True)
        path = self._path_for_key(key)
        tmp_path = path.with_suffix(".tmp")

        payload = {"fetched_at": time.time(), "key": key, "json": value}
        tmp_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        tmp_path.replace(path)


