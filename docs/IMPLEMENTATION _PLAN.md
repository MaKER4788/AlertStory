# ALERTSTORY
## Software Implementation Plan

**Project:** C2 – The Alerts Nobody Opens  
**Version:** 1.0  
**Date:** 26 December 2026  
**Deadline:** 30 December 2026  
**Project Category:** Cybersecurity  
**Dataset:** CIC-IDS2017

---

## 1. Project Objective

Develop AlertStory, a cybersecurity platform that converts disconnected security alerts into prioritised, explainable attack stories.

The platform will:
- Ingest security event datasets.
- Preprocess and validate security records.
- Identify relationships between alerts.
- Group related alerts into incidents.
- Calculate explainable risk scores.
- Generate chronological attack timelines.
- Display supporting evidence through a web dashboard.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React.js |
| Styling | Tailwind CSS |
| Backend | Python + FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Data Processing | Pandas + NumPy |
| Visualisation | Recharts |
| AI Integration | NVIDIA NIM (Optional) |
| Dataset | CIC-IDS2017 |
| Version Control | Git + GitHub |

## 3. Development Timeline

### Day 1 — 26 December: Foundation

**Objective:** Establish the development environment and dataset ingestion pipeline.

Tasks:
- Create GitHub repository.
- Configure React frontend.
- Configure FastAPI backend.
- Configure PostgreSQL.
- Configure SQLAlchemy.
- Create initial database models.
- Download and inspect CIC-IDS2017.
- Implement CSV upload endpoint.
- Implement dataset validation.

**Deliverable:** Functional CSV upload and validation.

**Git Commit:** `feat: initialize backend and dataset ingestion`

### Day 2 — 27 December: Alert Processing and Correlation

**Objective:** Develop the core alert correlation engine.

Tasks:
- Implement data preprocessing.
- Normalise timestamps and fields.
- Map dataset records into internal Alert objects.
- Implement configurable correlation rules.
- Identify potentially related events.
- Generate incident groups.
- Store incidents in PostgreSQL.
- Establish incident-alert relationships.

**Deliverable:** Raw security records converted into structured incident groups.

**Git Commit:** `feat: implement alert correlation engine`

### Day 3 — 28 December: Risk Intelligence

**Objective:** Convert incident groups into explainable attack stories.

Tasks:
- Implement risk scoring service.
- Define severity thresholds.
- Generate supporting evidence.
- Generate chronological timelines.
- Implement incident summaries.
- Create incident detail APIs.
- Test scoring and correlation logic.

**Deliverable:** Incidents with risk scores, timelines and supporting evidence.

**Git Commit:** `feat: implement risk scoring and incident stories`

### Day 4 — 29 December: Frontend Development

**Objective:** Build and integrate the security analyst dashboard.

Tasks:
- Create dashboard overview.
- Create incident listing page.
- Create risk severity indicators.
- Create attack timeline interface.
- Create evidence panel.
- Integrate FastAPI endpoints.
- Implement loading and error states.
- Test frontend-backend communication.

**Deliverable:** Functional web application.

**Git Commit:** `feat: integrate security incident dashboard`

### Day 5 — 30 December: Testing and Submission

**Objective:** Finalise the MVP and prepare the demonstration.

Tasks:
- Test dataset ingestion.
- Test alert correlation.
- Verify risk calculations.
- Verify incident timelines.
- Test invalid CSV handling.
- Fix critical bugs.
- Prepare demo dataset.
- Prepare architecture diagram.
- Prepare presentation.
- Rehearse the demonstration.

**Deliverable:** Submission-ready AlertStory MVP.

**Git Commit:** `release: prepare AlertStory MVP`

---

## 4. Backend Development Sequence

The backend must be developed in the following order:

1. PostgreSQL connection.
2. SQLAlchemy configuration.
3. Database models.
4. Dataset ingestion.
5. Data preprocessing.
6. Alert correlation engine.
7. Incident grouping.
8. Risk scoring engine.
9. Evidence generation.
10. Attack story generation.
11. REST API integration.
12. Optional AI summary service.

## 5. Frontend Modules

### Module 1: Overview Dashboard
- Total alerts processed.
- Total incidents.
- Critical and high-risk incidents.
- Incident severity distribution.

### Module 2: Incident Management
- Incident listing.
- Risk score.
- Severity classification.
- Investigation status.

### Module 3: Attack Story
- Chronological event timeline.
- Related alerts.
- Incident summary.

### Module 4: Evidence Analysis
- Correlation reasons.
- Supporting records.
- Risk score breakdown.

## 6. Team Responsibilities

| Role | Responsibility |
|---|---|
| Developer 1 | Backend and database |
| Developer 2 | Dataset processing and correlation |
| Developer 3 | Frontend development |
| Developer 4 | Integration, testing and presentation |

Responsibilities can be combined according to team size.

## 7. Testing Strategy

### Unit Testing
- Dataset validation.
- Preprocessing.
- Correlation logic.
- Risk score calculation.
- Incident generation.

### Integration Testing
- Dataset upload to backend.
- Database operations.
- Correlation to incident generation.
- API to frontend integration.

### System Testing
- Complete upload-to-incident workflow.
- Timeline generation.
- Evidence display.
- Dashboard statistics.
- Error handling.

## 8. MVP Acceptance Criteria

The project will be considered ready when:

- CSV upload works.
- Dataset preprocessing works.
- Alerts are stored correctly.
- Related alerts are grouped.
- Incidents are generated.
- Risk scores are calculated.
- Supporting evidence is displayed.
- Attack timelines are generated.
- Dashboard displays backend data.
- End-to-end demonstration works.

## 9. Scope Management

The following features are excluded from the initial MVP:

- Live packet monitoring.
- Production SIEM integration.
- Automated network blocking.
- Custom ML model training.
- Enterprise authentication.
- Complex threat intelligence integrations.
- Mandatory external LLM dependency.

These features may be considered in future versions.

## 10. Technical Architecture Principles

1. Correlation logic must remain independent of the LLM.
2. Risk scores must be explainable.
3. AI-generated summaries must not modify original evidence.
4. Dataset processing must handle malformed records.
5. Backend modules must remain independently maintainable.
6. The application must function without external AI APIs.

## 11. Final Demonstration Workflow

The final presentation will demonstrate:

1. Uploading a CIC-IDS2017 dataset.
2. Processing and validating records.
3. Identifying potentially related alerts.
4. Generating an incident.
5. Calculating the risk score.
6. Displaying the supporting evidence.
7. Generating an attack timeline.
8. Presenting the incident through the dashboard.

## 12. Final Deliverables

- Functional React dashboard.
- FastAPI backend.
- PostgreSQL database.
- Dataset ingestion module.
- Alert correlation engine.
- Risk scoring engine.
- Incident story generator.
- Evidence visualisation.
- Project architecture diagram.
- Technical documentation.
- Final presentation.

---

**Document Owner:** AlertStory Development Team  
**Document Version:** 1.0  
**Status:** Development Baseline