"""Input validation helpers."""

from typing import Any


def is_valid_csv_filename(filename: str) -> bool:
    return bool(filename) and filename.lower().endswith(".csv")


def validate_required_columns(headers: list[str], required: list[str]) -> list[str]:
    """Return missing required columns."""
    return [col for col in required if col not in headers]
