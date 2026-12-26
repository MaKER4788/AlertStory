"""Alert correlation service (Phase 3)."""

from typing import Any


def are_temporally_close(ts1, ts2, window_minutes: int = 5) -> bool:
    """Check if two timestamps are within a time window."""
    delta = abs((ts1 - ts2).total_seconds())
    return delta <= window_minutes * 60


def share_identifier(a: dict[str, Any], b: dict[str, Any]) -> bool:
    """Check if two alerts share a network identifier (source or destination IP/port)."""
    ids_a = {
        a.get("source_ip"),
        a.get("destination_ip"),
        str(a.get("source_port")) if a.get("source_port") else None,
        str(a.get("destination_port")) if a.get("destination_port") else None,
    }
    ids_b = {
        b.get("source_ip"),
        b.get("destination_ip"),
        str(b.get("source_port")) if b.get("source_port") else None,
        str(b.get("destination_port")) if b.get("destination_port") else None,
    }
    ids_a.discard(None)
    ids_b.discard(None)
    return bool(ids_a & ids_b)
