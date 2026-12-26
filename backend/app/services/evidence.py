"""Evidence generation service (Phase 3)."""

from typing import Any


def build_evidence(
    evidence_type: str,
    description: str,
    evidence_data: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build an evidence record."""
    return {
        "evidence_type": evidence_type,
        "description": description,
        "evidence_data": evidence_data or {},
    }
