"""Tests for the origin check."""

import pytest

from app.core.config import settings
from app.core.errors import ApiError
from app.core.origin import check_origin


def test_a_write_from_the_app_is_allowed() -> None:
    check_origin(settings.cors_origins[0])


def test_a_write_without_an_origin_is_allowed() -> None:
    check_origin(None)


def test_a_write_from_another_site_is_rejected() -> None:
    with pytest.raises(ApiError) as raised:
        check_origin("https://elsewhere.example")
    assert raised.value.status_code == 403
    assert raised.value.code == "UNTRUSTED_ORIGIN"
