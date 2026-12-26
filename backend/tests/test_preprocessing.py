"""Unit tests for data preprocessing."""

from app.services.preprocessing import clean_record, normalize_column_name


def test_clean_record_strips_whitespace():
    record = {" source_ip ": " 192.168.1.1 ", "label": "  BENIGN  "}
    cleaned = clean_record(record)
    assert cleaned[" source_ip "] == "192.168.1.1"
    assert cleaned["label"] == "BENIGN"


def test_clean_record_normalizes_empties_to_none():
    record = {"source_ip": "", "destination_ip": "   ", "label": None}
    cleaned = clean_record(record)
    assert cleaned["source_ip"] is None
    assert cleaned["destination_ip"] is None
    assert cleaned["label"] is None


def test_normalize_column_name():
    assert normalize_column_name("Source IP") == "source_ip"
    assert normalize_column_name("Dst Port") == "dst_port"
    assert normalize_column_name("Flow Duration") == "flow_duration"
