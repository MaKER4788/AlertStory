"""Unit tests for dataset ingestion validation."""

from app.services.ingestion import validate_csv_headers


def test_validate_csv_headers_reports_missing():
    headers = ["timestamp", "source_ip"]
    required = ["timestamp", "source_ip", "destination_ip", "label"]
    missing = validate_csv_headers(headers, required)
    assert missing == ["destination_ip", "label"]


def test_validate_csv_headers_none_missing():
    headers = ["timestamp", "source_ip", "label"]
    required = ["timestamp", "source_ip"]
    assert validate_csv_headers(headers, required) == []
