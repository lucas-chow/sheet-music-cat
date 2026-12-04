"""The origin check.

A local server is still reachable from a page the browser loaded from the
internet, so every write checks the `Origin` header against the app's own
origin and rejects a mismatch (DEV-SEC-06).
"""

from urllib.parse import urlsplit

from fastapi import Request

from app.core.config import settings
from app.core.errors import ApiError, ErrorCode

#: The origins the app itself is served from.
ALLOWED_ORIGINS = frozenset(settings.cors_origins)


def check_origin(origin: str | None, request_host: str | None = None) -> None:
    """Reject a write that did not come from the app's own page.

    A request with no `Origin` header is not a browser's cross-site write —
    a `curl` or a test client sends none — so it is allowed through. An
    origin that names the host the request was addressed to is the app's own
    page, so it is allowed too.
    """
    if origin is None or origin in ALLOWED_ORIGINS:
        return
    if request_host and urlsplit(origin).netloc == request_host:
        return
    raise ApiError(
        403,
        "The request did not come from this application",
        ErrorCode.UNTRUSTED_ORIGIN,
    )


async def require_same_origin(request: Request) -> None:
    """The dependency a write route uses."""
    check_origin(request.headers.get("origin"), request.headers.get("host"))
