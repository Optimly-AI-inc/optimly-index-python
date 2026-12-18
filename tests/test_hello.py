"""Tests for the public client scaffold: imports, constants, and HTTP calls."""

from __future__ import annotations

import json

import httpx

import optimly


def test_hello() -> None:
    assert optimly.hello() == "optimly-index-python"


def test_base_url_is_https() -> None:
    assert optimly.BASE_URL == "https://optimly.ai"


def test_get_llms_txt_fetches_the_site_document() -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, text="# Optimly llms.txt\n", request=request)

    text = optimly.get_llms_txt(transport=httpx.MockTransport(handler))
    assert text == "# Optimly llms.txt\n"
    assert len(seen) == 1
    assert str(seen[0].url) == "https://optimly.ai/llms.txt"
    assert seen[0].method == "GET"
    assert seen[0].headers["user-agent"].startswith("optimly-python/")


def test_get_llms_txt_raises_on_http_error() -> None:
    transport = httpx.MockTransport(lambda request: httpx.Response(503, request=request))
    try:
        optimly.get_llms_txt(transport=transport)
    except httpx.HTTPStatusError as exc:
        assert exc.response.status_code == 503
    else:
        raise AssertionError("expected HTTPStatusError on a 503 response")


def _json_transport(payload: dict) -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=payload, request=request)

    return httpx.MockTransport(handler)


def test_query_uses_q_param() -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={"items": [], "count": 0}, request=request)

    result = optimly.query("stripe", transport=httpx.MockTransport(handler))
    assert result == {"items": [], "count": 0}
    assert seen[0].url.path == "/brands/query"
    assert seen[0].url.params["q"] == "stripe"


def test_query_by_uuid_uses_id_param() -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={"items": []}, request=request)

    optimly.query_by_uuid(
        "00000000-0000-4000-8000-000000000001",
        transport=httpx.MockTransport(handler),
    )
    assert seen[0].url.path == "/brands/query"
    assert seen[0].url.params["id"] == "00000000-0000-4000-8000-000000000001"


def test_query_by_slug_uses_slug_param() -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={"items": []}, request=request)

    optimly.query_by_slug("stripe", transport=httpx.MockTransport(handler))
    assert seen[0].url.path == "/brands/query"
    assert seen[0].url.params["slug"] == "stripe"


def test_get_brand_json_fetches_slug_payload() -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={"id": "b1", "slug": "stripe"}, request=request)

    data = optimly.get_brand_json("stripe", transport=httpx.MockTransport(handler))
    assert data == {"id": "b1", "slug": "stripe"}
    assert seen[0].url.path == "/brand/stripe.json"


def test_get_brand_llms_txt_fetches_markdown() -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, text="# Stripe\n", request=request)

    text = optimly.get_brand_llms_txt("stripe", transport=httpx.MockTransport(handler))
    assert text == "# Stripe\n"
    assert seen[0].url.path == "/brand/stripe/llms.txt"


def test_get_brandcomm_llms_txt_fetches_instructions() -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, text="# BrandComm\n", request=request)

    text = optimly.get_brandcomm_llms_txt(transport=httpx.MockTransport(handler))
    assert text == "# BrandComm\n"
    assert seen[0].url.path == "/brandcomm/llms.txt"


def test_create_brandcomm_returns_token_and_messages() -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        body = "\n".join(
            [
                json.dumps({"token": "bc_test", "url": "https://optimly.ai/brandcomm?token=bc_test"}),
                json.dumps({"id": "m1", "message": "Hello", "sender": "agent"}),
            ]
        )
        return httpx.Response(201, text=body, request=request)

    created = optimly.create_brandcomm(
        "00000000-0000-4000-8000-000000000001",
        "Hello",
        transport=httpx.MockTransport(handler),
    )
    assert created.token == "bc_test"
    assert created.url.endswith("?token=bc_test")
    assert created.messages == [{"id": "m1", "message": "Hello", "sender": "agent"}]
    assert seen[0].method == "POST"
    assert seen[0].url.path == "/brandcomm"
    assert seen[0].content == b"b=00000000-0000-4000-8000-000000000001&m=Hello"


def test_get_brandcomm_parses_ndjson() -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(
            200,
            text=json.dumps({"id": "m1", "message": "Hi"}) + "\n",
            request=request,
        )

    messages = optimly.get_brandcomm("bc_test", transport=httpx.MockTransport(handler))
    assert messages == [{"id": "m1", "message": "Hi"}]
    assert seen[0].url.params["token"] == "bc_test"


def test_post_brandcomm_sends_token_and_message() -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(
            201,
            text=json.dumps({"id": "m2", "message": "Reply"}) + "\n",
            request=request,
        )

    messages = optimly.post_brandcomm(
        "bc_test", "Reply", resolved=True, transport=httpx.MockTransport(handler)
    )
    assert messages == [{"id": "m2", "message": "Reply"}]
    assert seen[0].method == "POST"
    assert seen[0].content == b"token=bc_test&m=Reply&resolved=true"


def test_parse_ndjson_splits_only_on_newline() -> None:
    """U+2028 is valid JSON string content and must not split a record."""
    text = json.dumps({"message": "First\u2028second"}) + "\n" + json.dumps({"id": "m2"}) + "\n"
    messages = optimly._parse_ndjson(text)
    assert len(messages) == 2
    assert messages[0] == {"message": "First\u2028second"}
    assert messages[1] == {"id": "m2"}
