"""Smoke tests for the scaffold: the package imports and its constants hold."""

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
