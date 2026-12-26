"""Unit tests for risk scoring."""

from app.services.risk_scoring import compute_risk_score, SEVERITY_THRESHOLDS


def test_score_is_between_zero_and_hundred():
    result = compute_risk_score(event_count=1, severity_weight=0.1, correlation_strength=0.1, temporal_relevance=0.1)
    assert 0 <= result["risk_score"] <= 100


def test_high_event_count_raises_score():
    low = compute_risk_score(event_count=1, severity_weight=0.5, correlation_strength=0.5, temporal_relevance=0.5)
    high = compute_risk_score(event_count=50, severity_weight=0.5, correlation_strength=0.5, temporal_relevance=0.5)
    assert high["risk_score"] > low["risk_score"]


def test_severity_mapping():
    for threshold, severity in SEVERITY_THRESHOLDS:
        result = compute_risk_score(
            event_count=100,
            severity_weight=1.0,
            correlation_strength=1.0,
            temporal_relevance=1.0,
        )
        if result["risk_score"] >= threshold:
            assert result["severity"] == severity
            break


def test_reasons_are_present():
    result = compute_risk_score(event_count=3, severity_weight=0.9, correlation_strength=0.8, temporal_relevance=0.8)
    assert isinstance(result["reasons"], list)
    assert len(result["reasons"]) > 0
