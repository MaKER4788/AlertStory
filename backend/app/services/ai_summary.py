"""Optional AI summary service (Phase 5 / future)."""

from typing import Any


def generate_summary(incident_data: dict[str, Any]) -> dict[str, Any] | None:
    """Generate an AI summary if the service is configured; otherwise return None.

    The app must remain functional when this returns None (NFR-07).
    """
    return None
