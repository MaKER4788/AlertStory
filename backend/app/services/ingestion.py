"""Dataset ingestion service (Phase 3).

Column mapping is derived from an actual CIC-IDS2017 CSV file that was
downloaded and inspected during Phase 2. Do not invent column names —
validate required columns against whatever CSV is uploaded (FR-01/FR-02).
"""

from datetime import datetime
from typing import Any
from uuid import uuid4

import pandas as pd

# Mapping from real CIC-IDS2017 CSV headers (observed in sample_network_flows.csv)
# to internal Alert model field names. Only the fields we store explicitly are
# mapped here; every other column is captured in the `features` JSONB column.
CIC_IDS2017_COLUMN_MAP: dict[str, str] = {
    "Src IP": "source_ip",
    "Dst IP": "destination_ip",
    "Src Port": "source_port",
    "Dst Port": "destination_port",
    "Protocol": "protocol",
    "Timestamp": "timestamp",
    "Label": "label",
    # "Flow ID" is not stored as a dedicated column; it can live in `features`.
}

REQUIRED_COLUMNS: list[str] = ["Timestamp", "Src IP", "Dst IP", "Label"]


def map_csv_headers(headers: list[str]) -> dict[str, str]:
    """Return a mapping of CSV header -> internal field name for known columns."""
    return {h: CIC_IDS2017_COLUMN_MAP[h] for h in headers if h in CIC_IDS2017_COLUMN_MAP}


def validate_csv_headers(headers: list[str], required: list[str] | None = None) -> list[str]:
    """Return list of missing required columns."""
    required = required or REQUIRED_COLUMNS
    return [col for col in required if col not in headers]


def read_sample(path: str, n_rows: int = 5) -> list[dict[str, Any]]:
    """Read a small sample of rows from a CSV for inspection."""
    import csv

    rows: list[dict[str, Any]] = []
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            if i >= n_rows:
                break
            rows.append(row)
    return rows


def parse_timestamp(value: Any) -> datetime | None:
    """Parse a timestamp string into a datetime, returning None on failure.

    CIC-IDS2017 contains a known data-quality quirk: some rows use a 24-hour
    clock (e.g. hour 14) with an "AM" marker, which is a contradiction.
    We try a strict parse first, then a best-effort fallback that treats
    hours 13-23 as PM. Truly unparseable values still return None.
    """
    if value is None or (isinstance(value, str) and value.strip() == ""):
        return None
    try:
        return pd.to_datetime(value, errors="raise", utc=True).to_pydatetime()
    except Exception:
        pass
    # Best-effort fallback for the CIC-IDS2017 AM/PM quirk:
    # some rows use a 24-hour clock (e.g. hour 14) with an "AM" marker.
    if isinstance(value, str):
        stripped = value.strip()
        if stripped.endswith(" AM"):
            # Extract the hour portion to confirm it's > 12 (invalid with AM).
            try:
                # Format: M/D/YYYY H:MM:SS AM -> hour is between the last space before time and ":"
                time_part = stripped.split(" ")[-2]  # "H:MM:SS"
                hour = int(time_part.split(":")[0])
                if hour > 12:
                    corrected = stripped[:-3]  # drop trailing " AM" -> 24-hour time
                    return pd.to_datetime(corrected, errors="raise", utc=True).to_pydatetime()
            except (ValueError, IndexError):
                return None
    return None


def preprocess_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Clean and normalize a raw dataset DataFrame.

    Returns (cleaned_df, errors) where errors is a list of human-readable
    messages describing rows that were dropped or could not be parsed.
    """
    errors: list[str] = []
    df = df.copy()

    # Normalize column names: strip whitespace.
    df.columns = [str(c).strip() for c in df.columns]

    missing = validate_csv_headers(list(df.columns))
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")

    # Drop fully-empty rows.
    before = len(df)
    df = df.dropna(how="all")
    if len(df) < before:
        errors.append(f"Dropped {before - len(df)} fully-empty row(s)")

    # Parse timestamps; flag rows that fail.
    if "Timestamp" in df.columns:
        parsed = df["Timestamp"].apply(parse_timestamp)
        bad_mask = parsed.isna()
        bad_count = int(bad_mask.sum())
        if bad_count:
            errors.append(f"{bad_count} row(s) had unparseable timestamps and were dropped")
            df = df.loc[~bad_mask].copy()
            parsed = parsed.loc[~bad_mask]
        df["Timestamp"] = parsed.values

    # Normalize numeric fields (coerce errors to NaN, then to None).
    numeric_cols = ["Src Port", "Dst Port", "Protocol"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Strip whitespace from string columns.
    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].astype(str).str.strip()
            df[col] = df[col].replace({"nan": None, "None": None, "": None})

    return df, errors


def dataframe_to_alert_records(
    df: pd.DataFrame, dataset_id: str
) -> tuple[list[dict[str, Any]], list[str]]:
    """Convert a cleaned DataFrame into a list of alert record dicts.

    Returns (records, errors). Each record maps CSV columns to internal
    Alert fields; unmapped columns are stored in `features`.
    """
    records: list[dict[str, Any]] = []
    errors: list[str] = []
    header_map = map_csv_headers(list(df.columns))

    for idx, row in df.iterrows():
        try:
            record: dict[str, Any] = {
                "dataset_id": dataset_id,
            }
            features: dict[str, Any] = {}
            for col, val in row.items():
                if pd.isna(val):
                    val = None
                internal = header_map.get(col)
                if internal:
                    record[internal] = val
                else:
                    features[col] = val
            record["features"] = features
            records.append(record)
        except Exception as exc:  # pragma: no cover - defensive
            errors.append(f"Row {idx}: {exc}")

    return records, errors
