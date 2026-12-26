"""Dashboard endpoints (Phase 3: real PostgreSQL data)."""

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.incident import Incident
from app.models.alert import Alert

router = APIRouter()


@router.get("/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get dashboard statistics from the database."""
    # Total individual alerts (events) across all processed datasets.
    total_alerts = db.query(func.count(Alert.id)).scalar() or 0

    total_incidents = db.query(func.count(Incident.id)).scalar() or 0
    critical = (
        db.query(func.count(Incident.id)).filter(Incident.severity == "critical").scalar()
        or 0
    )
    high = (
        db.query(func.count(Incident.id)).filter(Incident.severity == "high").scalar()
        or 0
    )
    medium = (
        db.query(func.count(Incident.id)).filter(Incident.severity == "medium").scalar()
        or 0
    )
    low = (
        db.query(func.count(Incident.id)).filter(Incident.severity == "low").scalar()
        or 0
    )

    return {
        "total_alerts": total_alerts,
        "total_incidents": total_incidents,
        "critical_incidents": critical,
        "high_incidents": high,
        "medium_incidents": medium,
        "low_incidents": low,
    }
