"""Tests for the health probe and the error envelope."""

import pytest
from httpx import AsyncClient

from app.core.errors import ApiError, ErrorCode


async def test_healthz_returns_ok(client: AsyncClient) -> None:
    response = await client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_api_error_carries_detail_and_code() -> None:
    error = ApiError(422, "bad input", ErrorCode.VALIDATION_ERROR)
    assert error.status_code == 422
    assert error.detail == "bad input"
    assert error.code == "VALIDATION_ERROR"


@pytest.mark.parametrize(
    ("status_code", "code"),
    [(415, ErrorCode.UNSUPPORTED_FILE), (413, ErrorCode.FILE_TOO_LARGE)],
)
def test_error_codes_map_to_their_status(status_code: int, code: ErrorCode) -> None:
    error = ApiError(status_code, "detail", code)
    assert error.status_code == status_code
    assert error.code == str(code)
