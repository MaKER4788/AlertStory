"""Analysis endpoints — synchronous correlation pipeline (Phase 3).

Flow: load dataset alerts → correlate related events → group into incidents
→ calculate risk scores → generate evidence → store everything in PostgreSQL.

Correlation uses a hash-based identifier index (O(n * avg_group_size)) instead
of O(n²) pairwise comparison, so it scales to the full CIC-IDS2017 sample.
"""

from datetime import datetime, timedelta
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.dataset import Dataset
from app.models.alert import Alert
from app.models.incident import Incident
from app.models.incident_alert import IncidentAlert
from app.models.evidence import Evidence
from app.services.correlation import are_temporally_close, share_identifier
from app.services.risk_scoring import compute_risk_score
from app.services.evidence import build_evidence

router = APIRouter()


class CorrelationConfig(BaseModel):
    time_window_minutes: int = 5
    enable_identifier_matching: bool = True


class AnalysisRunRequest(BaseModel):
    dataset_id: str
    correlation_config: CorrelationConfig | None = None


class AnalysisRunResponse(BaseModel):
    analysis_id: str
    status: str
    message: str


def _identifier_key(alert: Alert) -> list[str]:
    """Return the list of network identifier values for an alert."""
    keys: list[str] = []
    if alert.source_ip:
        keys.append(f"src_ip:{alert.source_ip}")
    if alert.destination_ip:
        keys.append(f"dst_ip:{alert.destination_ip}")
    if alert.source_port is not None:
        keys.append(f"src_port:{alert.source_port}")
    if alert.destination_port is not None:
        keys.append(f"dst_port:{alert.destination_port}")
    return keys


@router.post("/run", response_model=AnalysisRunResponse)
def run_analysis(request: AnalysisRunRequest, db: Session = Depends(get_db)):
    """Run correlation analysis on a dataset (synchronous for MVP).

    Steps:
    1. Load all alerts for the dataset.
    2. Build identifier index → find candidate pairs sharing identifiers.
    3. Filter candidates by temporal proximity → Union-Find groups.
    4. Risk score + severity per incident.
    5. Evidence records per incident.
    6. Persist incidents, incident-alert links, evidence.
    """
    # 1. Load dataset + alerts.
    dataset = db.query(Dataset).filter(Dataset.id == request.dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    alerts = (
        db.query(Alert)
        .filter(Alert.dataset_id == request.dataset_id)
        .order_by(Alert.timestamp)
        .all()
    )
    if not alerts:
        raise HTTPException(status_code=400, detail="No alerts found for dataset")

    config = request.correlation_config or CorrelationConfig()
    window_minutes = config.time_window_minutes

    n = len(alerts)
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x: int, y: int) -> None:
        rx, ry = find(x), find(y)
        if rx != ry:
            parent[rx] = ry

    # 2. Build identifier index: identifier value -> set of alert indices.
    id_index: dict[str, set[int]] = {}
    for i, a in enumerate(alerts):
        for key in _identifier_key(a):
            id_index.setdefault(key, set()).add(i)

    # 3. For each alert, find candidates sharing any identifier, then check
    #    temporal proximity. Union related pairs.
    for i in range(n):
        a = alerts[i]
        candidate_indices: set[int] = set()
        for key in _identifier_key(a):
            candidate_indices.update(id_index.get(key, set()))
        candidate_indices.discard(i)  # remove self

        for j in candidate_indices:
            if j <= i:
                continue  # avoid duplicate work
            b = alerts[j]
            if are_temporally_close(a.timestamp, b.timestamp, window_minutes):
                union(i, j)

    # 4. Group alerts by connected component → incidents.
    groups: dict[int, list[int]] = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)

    incidents_created = 0
    for member_ids in groups.values():
        group_alerts = [alerts[i] for i in member_ids]
        timestamps = [a.timestamp for a in group_alerts]
        first_seen = min(timestamps)
        last_seen = max(timestamps)
        event_count = len(group_alerts)

        # Severity weight from labels (non-BENIGN raises weight).
        labels = [a.label or "BENIGN" for a in group_alerts]
        non_benign = sum(1 for l in labels if l and l.upper() != "BENIGN")
        severity_weight = min(0.3 + 0.7 * (non_benign / event_count), 1.0)

        # Correlation strength: fraction of unique identifier-sharing pairs
        # among all pairs in the group.
        related_pairs = 0
        total_pairs = event_count * (event_count - 1) // 2
        for x in range(event_count):
            ax = group_alerts[x]
            for y in range(x + 1, event_count):
                if share_identifier(
                    {
                        "source_ip": ax.source_ip,
                        "destination_ip": ax.destination_ip,
                        "source_port": ax.source_port,
                        "destination_port": ax.destination_port,
                    },
                    {
                        "source_ip": group_alerts[y].source_ip,
                        "destination_ip": group_alerts[y].destination_ip,
                        "source_port": group_alerts[y].source_port,
                        "destination_port": group_alerts[y].destination_port,
                    },
                ):
                    related_pairs += 1
        correlation_strength = (
            related_pairs / total_pairs if total_pairs else 0.0
        )

        # Temporal relevance: how tightly clustered in time.
        span_seconds = (last_seen - first_seen).total_seconds()
        window_seconds = window_minutes * 60
        temporal_relevance = (
            max(0.0, 1.0 - span_seconds / window_seconds) if window_seconds else 1.0
        )

        # Risk score.
        scoring = compute_risk_score(
            event_count=event_count,
            severity_weight=severity_weight,
            correlation_strength=correlation_strength,
            temporal_relevance=temporal_relevance,
        )

        top_label = max(set(labels), key=labels.count) if labels else "Unknown"
        title = f"{top_label} activity ({event_count} events)"

        incident = Incident(
            id=uuid4(),
            title=title,
            description=(
                f"Correlated group of {event_count} alerts from {first_seen} to {last_seen}. "
                f"Top label: {top_label}."
            ),
            risk_score=scoring["risk_score"],
            severity=scoring["severity"],
            first_seen=first_seen,
            last_seen=last_seen,
            status="open",
            event_count=event_count,
        )
        db.add(incident)
        db.flush()

        # Incident-alert links.
        for a in group_alerts:
            reason_parts: list[str] = []
            if are_temporally_close(a.timestamp, first_seen, window_minutes):
                reason_parts.append("temporal_relationship")
            db.add(
                IncidentAlert(
                    id=uuid4(),
                    incident_id=incident.id,
                    alert_id=a.id,
                    relationship_reason=", ".join(reason_parts) or "correlated",
                    correlation_score=correlation_strength,
                )
            )

        # Evidence records.
        evidence_items = [
            build_evidence(
                "temporal_relationship",
                f"Events span {int(span_seconds)}s within {window_minutes}-minute window",
                {
                    "first_seen": first_seen.isoformat(),
                    "last_seen": last_seen.isoformat(),
                    "span_seconds": span_seconds,
                },
            ),
            build_evidence(
                "shared_identifier",
                f"{related_pairs} related alert pairs share network identifiers",
                {"related_pairs": related_pairs, "total_pairs": total_pairs},
            ),
        ]
        if non_benign > 0:
            evidence_items.append(
                build_evidence(
                    "event_severity",
                    f"{non_benign} of {event_count} events are non-benign ({top_label})",
                    {
                        "non_benign_count": non_benign,
                        "total_count": event_count,
                        "top_label": top_label,
                    },
                )
            )
        for ev in evidence_items:
            db.add(
                Evidence(
                    id=uuid4(),
                    incident_id=incident.id,
                    evidence_type=ev["evidence_type"],
                    description=ev["description"],
                    evidence_data=ev["evidence_data"],
                )
            )

        incidents_created += 1

    db.commit()

    return AnalysisRunResponse(
        analysis_id=str(uuid4()),
        status="completed",
        message=f"Analysis complete: {incidents_created} incident(s) generated from {n} alert(s).",
    )


@router.get("/{analysis_id}/status")
def get_analysis_status(analysis_id: str):
    """Get analysis status (synchronous → always completed once returned)."""
    return {"analysis_id": analysis_id, "status": "completed"}
