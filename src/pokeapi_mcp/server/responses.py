from __future__ import annotations

from typing import Any


def ok(data: Any) -> dict[str, Any]:
    return {"ok": True, "data": data}


def err(*, error_type: str, message: str, url: str | None = None, status_code: int | None = None) -> dict[str, Any]:
    error: dict[str, Any] = {"type": error_type, "message": message}
    if status_code is not None:
        error["status_code"] = status_code

    payload: dict[str, Any] = {"ok": False, "error": error}
    if url is not None:
        payload["url"] = url
    return payload


