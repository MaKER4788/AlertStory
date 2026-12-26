"""Unit tests for alert correlation."""

from datetime import datetime, timedelta

from app.services.correlation import are_temporally_close, share_identifier


def test_temporally_close_within_window():
    t1 = datetime(2026, 12, 26, 10, 0, 0)
    t2 = datetime(2026, 12, 26, 10, 3, 0)
    assert are_temporally_close(t1, t2, window_minutes=5) is True


def test_temporally_close_outside_window():
    t1 = datetime(2026, 12, 26, 10, 0, 0)
    t2 = datetime(2026, 12, 26, 10, 10, 0)
    assert are_temporally_close(t1, t2, window_minutes=5) is False


def test_share_identifier_true():
    a = {"source_ip": "10.0.0.1", "destination_ip": "10.0.0.2", "source_port": 1234, "destination_port": 80}
    b = {"source_ip": "10.0.0.1", "destination_ip": "10.0.0.3", "source_port": 5678, "destination_port": 443}
    assert share_identifier(a, b) is True


def test_share_identifier_false():
    a = {"source_ip": "10.0.0.1", "destination_ip": "10.0.0.2", "source_port": 1234, "destination_port": 80}
    b = {"source_ip": "10.0.0.9", "destination_ip": "10.0.0.8", "source_port": 1, "destination_port": 2}
    assert share_identifier(a, b) is False
