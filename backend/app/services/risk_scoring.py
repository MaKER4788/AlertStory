"""Risk scoring service (Phase 3)."""

from typing import Any


SEVERITY_THRESHOLDS = [
    (80, "critical"),
    (60, "high"),
    (30, "medium"),
    (0, "low"),
]


def compute_risk_score(
    event_count: int,
    severity_weight: float,
    correlation_strength: float,
    temporal_relevance: float,
) -> dict[str, Any]:
    """Compute a normalized risk score (0-100) with explainable reasons.

    Formula (illustrative, to be calibrated against the dataset):
        score = 40 * severity_weight + 30 * correlation_strength
                + 20 * temporal_relevance + 10 * min(event_count / 10, 1.0)
    """
    event_factor = min(event_count / 10.0, 1.0)
    score = (
        40 * severity_weight
        + 30 * correlation_strength
        + 20 * temporal_relevance
        + 10 * event_factor
    )
    score = max(0.0, min(100.0, round(score, 2)))

    severity = "low"
    for threshold, sev in SEVERITY_THRESHOLDS:
        if score >= threshold:
            severity = sev
            break

    reasons: list[str] = []
    if event_count > 1:
        reasons.append(f"Multiple related events detected ({event_count})")
    if correlation_strength >= 0.7:
        reasons.append("Strong correlation between events")
    if severity_weight >= 0.7:
        reasons.append("High-severity activity identified")
    if temporal_relevance >= 0.7:
        reasons.append("Events are temporally close")
    if not reasons:
        reasons.append("Baseline risk factors observed")

    return {
        "risk_score": score,
        "severity": severity,
        "reasons": reasons,
    }
