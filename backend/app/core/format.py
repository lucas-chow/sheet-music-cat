"""Date and number formatting, shared by the API (DEV-FMT-01, DEV-FMT-03)."""

from datetime import UTC, datetime


def to_utc_iso(value: datetime) -> str:
    """A UTC timestamp in ISO 8601 with a `Z` suffix.

    The database stores naive UTC values; the API sends them as UTC.
    """
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)
    return value.astimezone(UTC).isoformat().replace("+00:00", "Z")
