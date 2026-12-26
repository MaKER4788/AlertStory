"""Attack story / timeline generator (Phase 3)."""

from typing import Any


def build_timeline(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Sort events chronologically by timestamp."""
    return sorted(events, key=lambda e: e.get("timestamp", ""))
