"""Read-only client for the public Optimly Brand Index.

Every call is an anonymous HTTP GET against https://optimly.ai: no API key,
token, or account. See spec/17 for the contract this wraps.
"""

import httpx

__version__ = "0.0.1"

BASE_URL = "https://optimly.ai"

LLMS_TXT_PATH = "/llms.txt"


def hello() -> str:
    """Scaffold entry point, replaced by the HTTP client in the next step."""
    return "optimly-index-python"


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
    headers = {"user-agent": f"optimly-python/{__version__}"}
    with httpx.Client(timeout=timeout, transport=transport, headers=headers) as client:
        response = client.get(f"{BASE_URL}{LLMS_TXT_PATH}")
        response.raise_for_status()
        return response.text
