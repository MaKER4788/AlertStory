"""Incident endpoints (Phase 3: real PostgreSQL data)."""

from typing import Any
from uuid import UUID

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session, joinedload

from app.database.connection import get_db
from app.models.incident import Incident
from app.models.incident_alert import IncidentAlert
from app.models.evidence import Evidence
from app.models.incident_summary import IncidentSummary
from app.models.alert import Alert

router = APIRouter()


def _incident_to_dict(db: Session, inc: Incident) -> dict[str, Any]:
    alert_links = [
        {
            "alert_id": str(link.alert_id),
            "relationship_reason": link.relationship_reason,
            "correlation_score": link.correlation_score,
        }
        for link in inc.alert_links
    ]
    return {
        "id": str(inc.id),
        "title": inc.title,
        "description": inc.description,
        "risk_score": inc.risk_score,
        "severity": inc.severity,
        "status": inc.status,
        "event_count": inc.event_count,
        "first_seen": inc.first_seen.isoformat() if inc.first_seen else None,
        "last_seen": inc.last_seen.isoformat() if inc.last_seen else None,
        "created_at": inc.created_at.isoformat() if inc.created_at else None,
        "alert_links": alert_links,
    }


@router.get("", response_model=list[dict])
def list_incidents(
    db: Session = Depends(get_db),
    severity: str | None = Query(None),
    status: str | None = Query(None),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
):
    """List all incidents with optional filtering."""
    q = db.query(Incident).options(joinedload(Incident.alert_links))
    if severity:
        q = q.filter(Incident.severity == severity.lower())
    if status:
        q = q.filter(Incident.status == status)
    incidents = q.offset(offset).limit(limit).all()
    return [_incident_to_dict(db, inc) for inc in incidents]


@router.get("/{incident_id}")
def get_incident(incident_id: str, db: Session = Depends(get_db)):
    """Get incident details with alert links."""
    try:
        uid = UUID(incident_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid incident ID")
    inc = (
        db.query(Incident)
        .options(joinedload(Incident.alert_links))
        .filter(Incident.id == uid)
        .first()
    )
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    return _incident_to_dict(db, inc)


@router.get("/{incident_id}/timeline")
def get_incident_timeline(incident_id: str, db: Session = Depends(get_db)):
    """Get incident timeline (chronological event list)."""
    try:
        uid = UUID(incident_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid incident ID")
    inc = db.query(Incident).filter(Incident.id == uid).first()
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")

    links = (
        db.query(IncidentAlert)
        .filter(IncidentAlert.incident_id == uid)
        .all()
    )
    alert_ids = [link.alert_id for link in links]
    alerts = db.query(Alert).filter(Alert.id.in_(alert_ids)).all() if alert_ids else []

    alert_map = {str(a.id): a for a in alerts}
    events = []
    for link in links:
        a = alert_map.get(str(link.alert_id))
        if a:
            events.append(
                {
                    "timestamp": a.timestamp.isoformat() if a.timestamp else None,
                    "event_description": f"{a.label or 'Unknown'} alert: {a.source_ip or '?'} → {a.destination_ip or '?'}",
                    "alert_id": str(a.id),
                    "evidence": link.relationship_reason or "correlated",
                }
            )
    events.sort(key=lambda e: e["timestamp"] or "")
    return events


@router.get("/{incident_id}/evidence")
def get_incident_evidence(incident_id: str, db: Session = Depends(get_db)):
    """Get incident evidence."""
    try:
        uid = UUID(incident_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid incident ID")
    inc = db.query(Incident).filter(Incident.id == uid).first()
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    evidence = db.query(Evidence).filter(Evidence.incident_id == uid).all()
    return [
        {
            "id": str(e.id),
            "evidence_type": e.evidence_type,
            "description": e.description,
            "evidence_data": e.evidence_data,
            "created_at": e.created_at.isoformat() if e.created_at else None,
        }
        for e in evidence
    ]


@router.get("/{incident_id}/summary")
def get_incident_summary(incident_id: str, db: Session = Depends(get_db)):
    """Get incident summary."""
    try:
        uid = UUID(incident_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid incident ID")
    inc = db.query(Incident).filter(Incident.id == uid).first()
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    summary = (
        db.query(IncidentSummary)
        .filter(IncidentSummary.incident_id == uid)
        .order_by(IncidentSummary.generated_at.desc())
        .first()
    )
    if not summary:
        # Generate a rule-based summary on the fly.
        summary_text = (
            f"Incident {inc.title}: {inc.event_count} correlated events "
            f"from {inc.first_seen} to {inc.last_seen}. "
            f"Risk score {inc.risk_score} ({inc.severity})."
        )
        return {
            "incident_id": incident_id,
            "summary": summary_text,
            "summary_type": "rule_based",
            "generated_at": None,
        }
    return {
        "incident_id": incident_id,
        "summary": summary.summary,
        "summary_type": summary.summary_type,
        "generated_at": summary.generated_at.isoformat() if summary.generated_at else None,
    }
