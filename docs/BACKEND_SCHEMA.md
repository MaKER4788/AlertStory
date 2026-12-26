# ALERTSTORY
## Backend Schema & Database Design Document

**Project:** C2 – The Alerts Nobody Opens  
**Product:** AlertStory  
**Document:** Backend Schema Specification  
**Version:** 1.0  
**Date:** 26 December 2026  
**Status:** Draft

---

# 1. Introduction

## 1.1 Purpose

This document defines the backend architecture, database schema, entity relationships, API contracts and data flow for AlertStory.

The purpose is to establish a consistent backend structure for processing security alerts, correlating related events, generating incidents and presenting explainable attack stories.

## 1.2 Technology Stack

| Layer | Technology |
|---|---|
| Backend Framework | Python FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Data Processing | Pandas, NumPy |
| Validation | Pydantic |
| API Format | REST / JSON |
| Dataset | CIC-IDS2017 |
| AI Integration | Optional NVIDIA NIM |

# 2. Backend Architecture

The backend will follow a modular architecture.

```text
backend/
│
├── app/
│   ├── main.py
│   │
│   ├── config/
│   │   └── settings.py
│   │
│   ├── database/
│   │   ├── connection.py
│   │   └── base.py
│   │
│   ├── models/
│   │   ├── dataset.py
│   │   ├── alert.py
│   │   ├── incident.py
│   │   ├── incident_alert.py
│   │   └── evidence.py
│   │
│   ├── schemas/
│   │   ├── dataset.py
│   │   ├── alert.py
│   │   ├── incident.py
│   │   └── dashboard.py
│   │
│   ├── routers/
│   │   ├── datasets.py
│   │   ├── analysis.py
│   │   ├── incidents.py
│   │   └── dashboard.py
│   │
│   ├── services/
│   │   ├── ingestion.py
│   │   ├── preprocessing.py
│   │   ├── correlation.py
│   │   ├── risk_scoring.py
│   │   ├── story_generator.py
│   │   └── ai_summary.py
│   │
│   └── utils/
│       └── validators.py
│
├── tests/
├── requirements.txt
└── README.md
```

# 3. Database Design

The initial database consists of six primary entities.

1. Datasets
2. Alerts
3. Incidents
4. Incident Alerts
5. Evidence
6. Incident Summaries

## 3.1 Entity Relationship Diagram

```mermaid
erDiagram
    DATASETS ||--o{ ALERTS : contains
    INCIDENTS ||--o{ INCIDENT_ALERTS : includes
    ALERTS ||--o{ INCIDENT_ALERTS : belongs_to
    INCIDENTS ||--o{ EVIDENCE : supported_by
    INCIDENTS ||--o{ INCIDENT_SUMMARIES : generates

    DATASETS {
        uuid id PK
        string filename
        string status
        integer total_records
        datetime created_at
    }

    ALERTS {
        uuid id PK
        uuid dataset_id FK
        datetime timestamp
        string source_ip
        string destination_ip
        integer source_port
        integer destination_port
        string protocol
        string label
        json features
    }

    INCIDENTS {
        uuid id PK
        string title
        float risk_score
        string severity
        datetime first_seen
        datetime last_seen
        string status
    }

    INCIDENT_ALERTS {
        uuid id PK
        uuid incident_id FK
        uuid alert_id FK
        string relationship_reason
    }

    EVIDENCE {
        uuid id PK
        uuid incident_id FK
        string evidence_type
        string description
        json evidence_data
    }

    INCIDENT_SUMMARIES {
        uuid id PK
        uuid incident_id FK
        text summary
        string summary_type
        datetime generated_at
    }
```

# 4. Database Table Specifications

## 4.1 Datasets Table

Stores uploaded dataset information.

| Column | Type | Constraint |
|---|---|---|
| id | UUID | Primary Key |
| filename | VARCHAR(255) | NOT NULL |
| file_path | TEXT | Nullable |
| status | VARCHAR(30) | NOT NULL |
| total_records | INTEGER | DEFAULT 0 |
| valid_records | INTEGER | DEFAULT 0 |
| invalid_records | INTEGER | DEFAULT 0 |
| created_at | TIMESTAMP | NOT NULL |

Possible statuses:
- uploaded
- processing
- completed
- failed

## 4.2 Alerts Table

Stores individual security events extracted from the dataset.

| Column | Type | Constraint |
|---|---|---|
| id | UUID | Primary Key |
| dataset_id | UUID | Foreign Key |
| timestamp | TIMESTAMP | NOT NULL |
| source_ip | VARCHAR(45) | Nullable |
| destination_ip | VARCHAR(45) | Nullable |
| source_port | INTEGER | Nullable |
| destination_port | INTEGER | Nullable |
| protocol | VARCHAR(30) | Nullable |
| label | VARCHAR(100) | Nullable |
| features | JSONB | Nullable |
| created_at | TIMESTAMP | NOT NULL |

**Important:** The features column stores additional network-flow attributes from CIC-IDS2017 without requiring every dataset column to become a separate database column.

## 4.3 Incidents Table

Stores groups of potentially related alerts.

| Column | Type | Constraint |
|---|---|---|
| id | UUID | Primary Key |
| title | VARCHAR(255) | NOT NULL |
| description | TEXT | Nullable |
| risk_score | FLOAT | NOT NULL |
| severity | VARCHAR(20) | NOT NULL |
| first_seen | TIMESTAMP | NOT NULL |
| last_seen | TIMESTAMP | NOT NULL |
| status | VARCHAR(30) | DEFAULT open |
| event_count | INTEGER | DEFAULT 0 |
| created_at | TIMESTAMP | NOT NULL |

Severity values:
- low
- medium
- high
- critical

Incident status values:
- open
- investigating
- resolved

## 4.4 Incident Alerts Table

This is the junction table connecting incidents and alerts.

One incident can contain multiple alerts.

An alert can also be associated with multiple incidents if the correlation design permits overlapping relationships.

| Column | Type | Constraint |
|---|---|---|
| id | UUID | Primary Key |
| incident_id | UUID | Foreign Key |
| alert_id | UUID | Foreign Key |
| relationship_reason | TEXT | Nullable |
| correlation_score | FLOAT | Nullable |
| created_at | TIMESTAMP | NOT NULL |

A unique constraint should be applied to the combination of incident_id and alert_id.

## 4.5 Evidence Table

Stores the evidence supporting incident classification and prioritisation.

| Column | Type | Constraint |
|---|---|---|
| id | UUID | Primary Key |
| incident_id | UUID | Foreign Key |
| evidence_type | VARCHAR(100) | NOT NULL |
| description | TEXT | NOT NULL |
| evidence_data | JSONB | Nullable |
| created_at | TIMESTAMP | NOT NULL |

Example evidence types:
- temporal_relationship
- shared_identifier
- repeated_activity
- event_severity
- unusual_network_pattern

## 4.6 Incident Summaries Table

Stores generated incident explanations.

| Column | Type | Constraint |
|---|---|---|
| id | UUID | Primary Key |
| incident_id | UUID | Foreign Key |
| summary | TEXT | NOT NULL |
| summary_type | VARCHAR(30) | NOT NULL |
| generated_at | TIMESTAMP | NOT NULL |

Summary types:
- rule_based
- ai_generated

AI-generated summaries must remain separate from actual detection evidence.

# 5. Database Relationships

| Relationship | Type |
|---|---|
| Dataset → Alerts | One-to-Many |
| Incident → Alerts | Many-to-Many |
| Incident → Evidence | One-to-Many |
| Incident → Summaries | One-to-Many |

# 6. API Schema

Base URL:

```text
/api/v1
```

## 6.1 Dataset APIs

### Upload Dataset

```http
POST /api/v1/datasets/upload
Content-Type: multipart/form-data
```

Response:

```json
{
  "dataset_id": "uuid",
  "filename": "dataset.csv",
  "status": "uploaded",
  "message": "Dataset uploaded successfully"
}
```

### Get All Datasets

```http
GET /api/v1/datasets
```

### Get Dataset Status

```http
GET /api/v1/datasets/{dataset_id}/status
```

Response:

```json
{
  "dataset_id": "uuid",
  "status": "completed",
  "total_records": 10000,
  "valid_records": 9950,
  "invalid_records": 50
}
```

## 6.2 Analysis APIs

### Start Analysis

```http
POST /api/v1/analysis/run
```

Request:

```json
{
  "dataset_id": "uuid",
  "correlation_config": {
    "time_window_minutes": 5,
    "enable_identifier_matching": true
  }
}
```

Response:

```json
{
  "analysis_id": "uuid",
  "status": "processing",
  "message": "Analysis started"
}
```

### Get Analysis Status

```http
GET /api/v1/analysis/{analysis_id}/status
```

## 6.3 Incident APIs

### Get All Incidents

```http
GET /api/v1/incidents
```

Optional filters:

```text
?severity=high
?status=open
?limit=20
?offset=0
```

### Get Incident Details

```http
GET /api/v1/incidents/{incident_id}
```

Response:

```json
{
  "id": "uuid",
  "title": "Suspicious Network Activity",
  "risk_score": 85,
  "severity": "critical",
  "event_count": 4,
  "status": "open",
  "first_seen": "2026-12-26T10:00:00Z",
  "last_seen": "2026-12-26T10:05:00Z"
}
```

### Get Incident Timeline

```http
GET /api/v1/incidents/{incident_id}/timeline
```

### Get Incident Evidence

```http
GET /api/v1/incidents/{incident_id}/evidence
```

### Get Incident Summary

```http
GET /api/v1/incidents/{incident_id}/summary
```

## 6.4 Dashboard APIs

### Get Dashboard Statistics

```http
GET /api/v1/dashboard/stats
```

Response:

```json
{
  "total_alerts": 10000,
  "total_incidents": 120,
  "critical_incidents": 10,
  "high_incidents": 25,
  "medium_incidents": 45,
  "low_incidents": 40
}
```

# 7. Risk Scoring Data Contract

The risk scoring service will accept incident-related event information.

Input:

```json
{
  "event_count": 4,
  "severity_weight": 0.9,
  "correlation_strength": 0.85,
  "temporal_relevance": 0.8
}
```

Output:

```json
{
  "risk_score": 85,
  "severity": "critical",
  "reasons": [
    "Multiple related events detected",
    "Strong correlation between events",
    "High-severity activity identified"
  ]
}
```

The values above are illustrative. The actual scoring formula and calibration must be implemented and documented separately.

# 8. Backend Processing Workflow

```text
CSV Upload
    |
    v
Dataset Validation
    |
    v
Data Preprocessing
    |
    v
Alert Records Creation
    |
    v
Correlation Engine
    |
    v
Incident Grouping
    |
    v
Risk Scoring
    |
    v
Evidence Generation
    |
    v
Attack Story Generation
    |
    v
Optional AI Summary
    |
    v
PostgreSQL Storage
    |
    v
REST API
    |
    v
React Dashboard
```

# 9. Data Validation Rules

1. Dataset files must be CSV.
2. Required columns must be validated before processing.
3. Timestamps must be parseable.
4. Invalid numerical values must be handled.
5. Uploaded content must never be executed.
6. Risk scores must remain within 0–100.
7. Incident severity must follow configured thresholds.
8. Every incident-alert relationship must reference existing records.
9. Evidence must reference an existing incident.
10. AI summaries must not overwrite original event data or evidence.

# 10. Indexing and Performance

Recommended database indexes:

| Table | Indexed Column |
|---|---|
| Alerts | dataset_id |
| Alerts | timestamp |
| Alerts | source_ip |
| Alerts | destination_ip |
| Incidents | severity |
| Incidents | risk_score |
| Incidents | status |
| Incident Alerts | incident_id |
| Incident Alerts | alert_id |
| Evidence | incident_id |

For the hackathon MVP, database optimisation should remain simple. Additional indexing and partitioning can be considered if the dataset size requires them.

# 11. Error Response Schema

All API errors should follow a consistent structure.

```json
{
  "success": false,
  "error": {
    "code": "INVALID_DATASET",
    "message": "Required columns are missing",
    "details": []
  }
}
```

Suggested HTTP status codes:

| Code | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Resource created |
| 400 | Invalid request |
| 404 | Resource not found |
| 413 | File too large |
| 422 | Validation error |
| 500 | Internal server error |

# 12. Implementation Priorities

## Phase 1 – Database Foundation
- Configure PostgreSQL.
- Configure SQLAlchemy.
- Create database models.
- Establish entity relationships.

## Phase 2 – Dataset Processing
- Implement upload endpoint.
- Implement CSV validation.
- Implement preprocessing.
- Store alert records.

## Phase 3 – Intelligence Layer
- Implement correlation service.
- Implement incident grouping.
- Implement risk scoring.
- Implement evidence generation.

## Phase 4 – API Integration
- Implement incident endpoints.
- Implement timeline endpoints.
- Implement dashboard statistics.
- Connect React frontend.

## Phase 5 – Optional AI
- Integrate LLM summary service.
- Validate generated summaries.
- Implement fallback behaviour.

# 13. Final Technical Constraints

1. This schema describes the hackathon MVP, not a production SIEM.
2. The actual CIC-IDS2017 CSV column structure must be verified before mapping fields.
3. Raw dataset files should be stored separately from relational metadata.
4. The correlation engine must remain independent of the LLM.
5. Incident risk scores must be explainable.
6. The system must support operation without external AI APIs.

---

**Document Owner:** AlertStory Development Team  
**Version:** 1.0  
**Status:** Draft for Technical Review