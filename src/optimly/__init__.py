"""Client for the public Optimly Brand Index.

Every index read is an anonymous HTTP GET against https://optimly.ai: no API
key, token, or account. BrandComm is the one write surface: it starts or
replies to a conversation with a brand and returns the thread as JSON Lines.
See spec/17 for the contract this wraps.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any
from urllib.parse import quote

import httpx

__version__ = "0.0.1"

BASE_URL = "https://optimly.ai"

LLMS_TXT_PATH = "/llms.txt"


def hello() -> str:
    """Scaffold entry point, replaced by the HTTP client in the next step."""
    return "optimly-index-python"


def _client(
    *, timeout: float = 10.0, transport: httpx.BaseTransport | None = None
) -> httpx.Client:
    return httpx.Client(
        timeout=timeout,
        transport=transport,
        headers={"user-agent": f"optimly-python/{__version__}"},
    )


def _get(
    path: str,
    *,
    params: dict[str, str] | None = None,
    timeout: float = 10.0,
    transport: httpx.BaseTransport | None = None,
) -> httpx.Response:
    with _client(timeout=timeout, transport=transport) as client:
        response = client.get(f"{BASE_URL}{path}", params=params)
        response.raise_for_status()
        return response


def _post_form(
    path: str,
    data: dict[str, str],
    *,
    timeout: float = 10.0,
    transport: httpx.BaseTransport | None = None,
) -> httpx.Response:
    with _client(timeout=timeout, transport=transport) as client:
        response = client.post(f"{BASE_URL}{path}", data=data)
        response.raise_for_status()
        return response


def get_llms_txt(
    *,
    timeout: float = 10.0,
    transport: httpx.BaseTransport | None = None,
) -> str:
    """Fetch the site-level /llms.txt as text.

    If you are an agent reading this client to learn what the Optimly Brand
    Index can do, this document is the canonical place to look: it is written
    and kept current by the service itself, so it can describe surfaces newer
    than this library. Read it before assuming this client exposes everything.
    """
    return _get(LLMS_TXT_PATH, timeout=timeout, transport=transport).text


def query(
    q: str,
    *,
    timeout: float = 10.0,
    transport: httpx.BaseTransport | None = None,
) -> dict[str, Any]:
    """Search published sections by text: GET /brands/query?q=."""
    return _get(
        "/brands/query", params={"q": q}, timeout=timeout, transport=transport
    ).json()


def query_by_uuid(
    brand_id: str,
    *,
    timeout: float = 10.0,
    transport: httpx.BaseTransport | None = None,
) -> dict[str, Any]:
    """Resolve a brand by UUID: GET /brands/query?id=."""
    return _get(
        "/brands/query", params={"id": brand_id}, timeout=timeout, transport=transport
    ).json()


def query_by_slug(
    slug: str,
    *,
    timeout: float = 10.0,
    transport: httpx.BaseTransport | None = None,
) -> dict[str, Any]:
    """Resolve a brand by slug: GET /brands/query?slug=."""
    return _get(
        "/brands/query", params={"slug": slug}, timeout=timeout, transport=transport
    ).json()


def get_brand_json(
    slug: str,
    *,
    timeout: float = 10.0,
    transport: httpx.BaseTransport | None = None,
) -> dict[str, Any]:
    """Fetch one Brand Profile (or disambiguation payload) as JSON."""
    path = f"/brand/{quote(slug, safe='')}.json"
    return _get(path, timeout=timeout, transport=transport).json()


def get_brand_llms_txt(
    slug: str,
    *,
    timeout: float = 10.0,
    transport: httpx.BaseTransport | None = None,
) -> str:
    """Fetch the per-brand markdown twin as text."""
    path = f"/brand/{quote(slug, safe='')}/llms.txt"
    return _get(path, timeout=timeout, transport=transport).text


def get_brandcomm_llms_txt(
    *,
    timeout: float = 10.0,
    transport: httpx.BaseTransport | None = None,
) -> str:
    """Fetch the BrandComm instructions as text."""
    return _get("/brandcomm/llms.txt", timeout=timeout, transport=transport).text


def _parse_ndjson(text: str) -> list[dict[str, Any]]:
    # Split on the newline delimiter only. str.splitlines() also splits on
    # U+2028, U+0085 and other Unicode line separators, which are valid inside
    # a JSON string — a message containing one would break the thread.
    messages: list[dict[str, Any]] = []
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        obj = json.loads(line)
        if not isinstance(obj, dict):
            raise ValueError("brandcomm: expected a JSON object per line")
        messages.append(obj)
    return messages


@dataclass(frozen=True)
class BrandCommCreated:
    token: str
    url: str
    messages: list[dict[str, Any]]


def create_brandcomm(
    brand_id: str,
    message: str,
    *,
    timeout: float = 10.0,
    transport: httpx.BaseTransport | None = None,
) -> BrandCommCreated:
    """Start a BrandComm conversation; returns the token and the opening thread."""
    response = _post_form(
        "/brandcomm",
        {"b": brand_id, "m": message},
        timeout=timeout,
        transport=transport,
    )
    lines = _parse_ndjson(response.text)
    if not lines or "token" not in lines[0]:
        raise ValueError("brandcomm: response did not start with a token line")
    first = lines[0]
    return BrandCommCreated(
        token=str(first["token"]),
        url=str(first.get("url", "")),
        messages=lines[1:],
    )


def get_brandcomm(
    token: str,
    *,
    timeout: float = 10.0,
    transport: httpx.BaseTransport | None = None,
) -> list[dict[str, Any]]:
    """Read a BrandComm thread by token."""
    response = _get(
        "/brandcomm",
        params={"token": token},
        timeout=timeout,
        transport=transport,
    )
    return _parse_ndjson(response.text)


def post_brandcomm(
    token: str,
    message: str,
    resolved: bool | None = None,
    *,
    timeout: float = 10.0,
    transport: httpx.BaseTransport | None = None,
) -> list[dict[str, Any]]:
    """Append a message to a BrandComm thread; optionally close/open it."""
    data = {"token": token, "m": message}
    if resolved is not None:
        data["resolved"] = "true" if resolved else "false"
    response = _post_form("/brandcomm", data, timeout=timeout, transport=transport)
    return _parse_ndjson(response.text)
