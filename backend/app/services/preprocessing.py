"""Data preprocessing service (Phase 3)."""

from typing import Any


def clean_record(record: dict[str, Any]) -> dict[str, Any]:
    """Clean a single record: strip whitespace, normalize empties to None."""
    cleaned: dict[str, Any] = {}
    for key, value in record.items():
        if value is None or (isinstance(value, str) and value.strip() == ""):
            cleaned[key] = None
        elif isinstance(value, str):
            cleaned[key] = value.strip()
        else:
            cleaned[key] = value
    return cleaned


def normalize_column_name(name: str) -> str:
    """Normalize a column name: lowercase, strip, replace spaces/slashes with underscores."""
    return name.strip().lower().replace(" ", "_").replace("/", "_").replace("-", "_")
