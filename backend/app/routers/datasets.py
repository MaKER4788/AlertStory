"""Dataset endpoints (Phase 3: real CSV ingestion)."""

import os
import shutil
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.dataset import Dataset
from app.models.alert import Alert
from app.services.ingestion import (
    validate_csv_headers,
    preprocess_dataframe,
    dataframe_to_alert_records,
    read_sample,
)

router = APIRouter()

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload", status_code=201)
async def upload_dataset(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload and ingest a CSV dataset.

    Flow: save file -> validate headers -> preprocess -> store Dataset
    -> bulk-insert Alert records -> return dataset summary.
    """
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are accepted.")

    dataset_id = str(uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{dataset_id}_{file.filename}")

    # Save the uploaded file.
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {exc}")
    finally:
        file.file.close()

    # Read and validate headers.
    try:
        sample = read_sample(file_path, n_rows=0)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Cannot read CSV: {exc}")

    # Re-open with pandas to get headers cleanly.
    import pandas as pd

    try:
        df_raw = pd.read_csv(file_path, nrows=0)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Cannot parse CSV headers: {exc}")

    headers = list(df_raw.columns)
    missing = validate_csv_headers(headers)
    if missing:
        raise HTTPException(
            status_code=422,
            detail=f"Missing required columns: {', '.join(missing)}",
        )

    # Preprocess the full file.
    try:
        df = pd.read_csv(file_path)
        df_clean, errors = preprocess_dataframe(df)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Preprocessing failed: {exc}")

    total_records = len(df_clean)

    # Convert to alert records and bulk-insert.
    records, record_errors = dataframe_to_alert_records(df_clean, dataset_id)
    valid_records = len(records)
    invalid_records = total_records - valid_records

    # Persist dataset metadata.
    dataset = Dataset(
        id=dataset_id,
        filename=file.filename,
        file_path=file_path,
        status="completed" if not record_errors else "completed",
        total_records=total_records,
        valid_records=valid_records,
        invalid_records=invalid_records,
    )
    db.add(dataset)
    db.flush()

    # Bulk-insert alerts.
    for rec in records:
        alert = Alert(**rec)
        db.add(alert)

    db.commit()

    return {
        "dataset_id": dataset_id,
        "filename": file.filename,
        "status": dataset.status,
        "total_records": total_records,
        "valid_records": valid_records,
        "invalid_records": invalid_records,
        "errors": errors[:10] + record_errors[:10],
        "message": "Dataset ingested successfully.",
    }


@router.get("")
def list_datasets(db: Session = Depends(get_db)):
    """List uploaded datasets."""
    datasets = db.query(Dataset).all()
    return [
        {
            "dataset_id": str(d.id),
            "filename": d.filename,
            "status": d.status,
            "total_records": d.total_records,
            "valid_records": d.valid_records,
            "invalid_records": d.invalid_records,
            "created_at": d.created_at.isoformat() if d.created_at else None,
        }
        for d in datasets
    ]


@router.get("/{dataset_id}/status")
def get_dataset_status(dataset_id: str, db: Session = Depends(get_db)):
    """Get processing status of a dataset."""
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return {
        "dataset_id": str(dataset.id),
        "status": dataset.status,
        "total_records": dataset.total_records,
        "valid_records": dataset.valid_records,
        "invalid_records": dataset.invalid_records,
    }
