# PART B — SOFTWARE REQUIREMENTS SPECIFICATION (SRS)

## 1. Introduction

### 1.1 Purpose

This document defines the functional and non-functional software requirements for AlertStory.

It serves as the technical reference for developers and testers implementing the application.

### 1.2 Scope

AlertStory is a web-based security analytics application that processes structured security event records and identifies potentially related events.

The application generates incident groups, risk scores, chronological timelines and evidence-based summaries.

### 1.3 Intended Audience

- Software developers.
- Frontend developers.
- Backend developers.
- Data processing developers.
- Security analysts.
- Software testers.
- Hackathon evaluators.

### 1.4 Definitions

| Term | Definition |
|---|---|
| Alert | A security-related event requiring attention |
| Correlation | Identifying relationships between events |
| Incident | A group of potentially related alerts |
| Attack Story | Chronological representation of related events |
| Risk Score | Numerical representation of incident priority |
| False Positive | An event incorrectly identified as suspicious |
| Evidence | Data supporting an incident classification |
| Dataset | Structured collection of security records |

## 2. Overall System Description

### 2.1 System Architecture

The system will follow a modular client-server architecture.

**Frontend:** React.js with Tailwind CSS.

**Backend:** Python with FastAPI.

**Data Processing:** Pandas and NumPy.

**Visualisation:** Recharts.

**Dataset:** CIC-IDS2017.

**Optional AI Integration:** NVIDIA NIM or another compatible LLM service.

### 2.2 Architectural Workflow

1. User uploads a CSV dataset.
2. Backend validates the uploaded file.
3. Data preprocessing module cleans and normalises records.
4. Correlation engine identifies potentially related records.
5. Incident grouping module creates incident entities.
6. Risk engine calculates incident scores.
7. Story generator creates chronological incident timelines.
8. Optional AI module generates natural-language summaries.
9. Frontend displays the processed results.

### 2.3 User Classes

**Analyst**
- Upload datasets.
- View alerts.
- Investigate incidents.
- Review risk scores.
- Examine supporting evidence.

**Administrator**
- Access the dashboard.
- Review processed datasets.
- Monitor incident summaries.

For the MVP, role-based access control is not mandatory.

## 3. Functional Requirements

### FR-01: Dataset Upload

The system shall allow users to upload CSV files containing structured security event records.

Inputs:
- CSV file.

Outputs:
- Upload confirmation.
- Dataset processing status.
- Validation errors, if applicable.

Acceptance Criteria:
- Valid CSV files can be uploaded.
- Invalid files produce readable error messages.
- Empty files are rejected.

### FR-02: Data Preprocessing

The system shall clean and normalise uploaded records before correlation.

Operations:
- Handle missing values.
- Normalise column names.
- Convert timestamps into a consistent format.
- Validate numerical fields.
- Remove exact duplicate records where appropriate.

Acceptance Criteria:
- Valid records are retained.
- Invalid records are identified.
- Preprocessing results are available for inspection.

### FR-03: Alert Correlation

The system shall identify potentially related security events using configurable correlation criteria.

Correlation criteria may include:
- Temporal proximity.
- Shared network identifiers.
- Similar event characteristics.
- Related activity patterns.

Acceptance Criteria:
- Related events can be grouped.
- Each grouping has identifiable supporting evidence.
- Correlation results are reproducible for the same input and configuration.

### FR-04: Incident Generation

The system shall generate incident records from correlated events.

Each incident shall contain:
- Unique incident ID.
- Associated alert IDs.
- First observed timestamp.
- Last observed timestamp.
- Number of associated events.
- Incident severity.
- Risk score.
- Supporting evidence.

Acceptance Criteria:
- Each incident has a unique identifier.
- Associated alerts are accessible.
- Incident records can be displayed in the dashboard.

### FR-05: Risk Scoring

The system shall calculate an explainable risk score for each incident.

The score shall consider configurable factors such as:
- Event severity.
- Number of related events.
- Temporal relationships.
- Strength of correlation.
- Relevant event characteristics.

The scoring model shall produce a normalised score between 0 and 100.

Proposed severity mapping:

| Score | Severity |
|---|---|
| 0–29 | Low |
| 30–59 | Medium |
| 60–79 | High |
| 80–100 | Critical |

These thresholds are initial design assumptions and must be calibrated against the dataset and demo scenarios.

Acceptance Criteria:
- Every generated incident receives a risk score.
- Severity corresponds to the configured thresholds.
- Supporting scoring factors are displayed.
- The system does not present the score as a probability of attack.

### FR-06: Attack Story Timeline

The system shall arrange related events chronologically.

Each timeline event shall display:
- Timestamp.
- Event description.
- Associated alert.
- Relevant evidence.

Acceptance Criteria:
- Events are displayed in chronological order.
- Users can inspect individual events.
- Users can navigate between incidents.

### FR-07: Evidence Explanation

The system shall display the evidence responsible for grouping and prioritising an incident.

Examples:
- Shared network identifier.
- Temporal relationship.
- Repeated suspicious event patterns.
- Event severity.

Acceptance Criteria:
- Each incident has an evidence section.
- The explanation references actual processed records.
- No unsupported event is introduced into the explanation.

### FR-08: Dashboard

The frontend shall provide a centralised interface for security investigation.

Dashboard components:
- Total alerts processed.
- Total incidents generated.
- Critical/high-priority incidents.
- Incident table.
- Risk distribution.
- Incident timeline.
- Evidence panel.

Acceptance Criteria:
- Dashboard updates after processing.
- Users can open an incident.
- Incident details are displayed correctly.

### FR-09: AI Incident Summary (Optional)

The system may generate natural-language summaries using an LLM.

Input:
- Incident metadata.
- Associated events.
- Risk score.
- Supporting evidence.

Output:
- Short incident description.
- Possible interpretation.
- Suggested investigation priority.

Acceptance Criteria:
- AI summaries are based on supplied incident data.
- AI-generated conclusions are clearly labelled.
- AI does not independently change the underlying risk score.
- The system remains functional if the AI service is unavailable.

## 4. External Interface Requirements

### 4.1 User Interface

The application shall provide:
- CSV upload interface.
- Processing status indicator.
- Security overview dashboard.
- Incident list.
- Incident details page.
- Attack timeline.
- Evidence panel.

### 4.2 Backend API Interfaces

Proposed REST API endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /api/datasets/upload | Upload dataset |
| GET | /api/datasets | List uploaded datasets |
| GET | /api/datasets/{id}/status | Processing status |
| POST | /api/analysis/run | Run correlation analysis |
| GET | /api/incidents | Retrieve incidents |
| GET | /api/incidents/{id} | Retrieve incident details |
| GET | /api/incidents/{id}/timeline | Retrieve incident timeline |
| GET | /api/dashboard/stats | Retrieve dashboard statistics |

These are proposed interfaces, not existing implemented endpoints.

## 5. Data Requirements

### 5.1 Input Data

The initial implementation shall use CIC-IDS2017 CSV records.

The dataset may contain network-flow attributes such as:

- Flow ID.
- Source IP.
- Source Port.
- Destination IP.
- Destination Port.
- Protocol.
- Timestamp.
- Flow duration.
- Packet and byte statistics.
- Dataset-provided labels.

The exact available columns must be verified against the selected CSV files before implementation.

### 5.2 Internal Data Models

**Dataset**

- dataset_id
- filename
- upload_timestamp
- processing_status
- total_records

**Alert**

- alert_id
- dataset_id
- timestamp
- source_identifier
- destination_identifier
- protocol
- event_features
- original_label (when available)

**Incident**

- incident_id
- title
- first_seen
- last_seen
- risk_score
- severity
- event_count
- evidence

**IncidentAlert**

- incident_id
- alert_id
- relationship_reason

**IncidentSummary**

- incident_id
- summary_text
- generated_at
- summary_type

## 6. Non-Functional Requirements

### NFR-01: Performance
The system should process the selected demo dataset within an acceptable time on the available development machine.

### NFR-02: Usability
The dashboard should be understandable without requiring users to inspect raw CSV records manually.

### NFR-03: Reliability
The application shall handle malformed input and processing errors gracefully.

### NFR-04: Security
- Validate uploaded files.
- Restrict accepted file formats.
- Avoid executing uploaded content.
- Protect sensitive data.
- Do not expose API credentials in frontend code.

### NFR-05: Maintainability
The system shall use modular components so that ingestion, preprocessing, correlation and scoring can be maintained independently.

### NFR-06: Explainability
The system shall provide reasons for incident grouping and risk prioritisation.

### NFR-07: Availability
The dashboard shall remain usable for core analysis even when optional external AI services are unavailable.

## 7. Error Handling Requirements

| Error | Expected Behaviour |
|---|---|
| Invalid file | Display validation error |
| Missing columns | Report missing required fields |
| Invalid timestamp | Flag invalid records |
| Empty dataset | Display empty dataset message |
| Backend unavailable | Display connection error |
| AI API unavailable | Skip AI summary |
| Analysis failure | Display processing failure status |

## 8. Testing Requirements

### Unit Testing
- CSV validation.
- Data preprocessing.
- Risk score calculation.
- Correlation logic.
- Incident generation.

### Integration Testing
- Frontend to backend communication.
- Dataset upload to processing pipeline.
- Correlation to incident generation.
- Incident generation to dashboard.

### System Testing
- Complete dataset upload workflow.
- Complete incident generation workflow.
- Timeline generation.
- Risk prioritisation.
- Error handling.

### Demo Testing
A sample dataset shall demonstrate:
1. Multiple security events being ingested.
2. Related events being grouped.
3. An incident being generated.
4. Risk scoring being calculated.
5. Supporting evidence being displayed.
6. A chronological attack story being presented.

## 9. Acceptance Criteria

The MVP will be considered ready for demonstration when:

- [ ] A user can upload a valid CSV dataset.
- [ ] The backend can preprocess the dataset.
- [ ] The correlation engine can identify related events.
- [ ] The system can generate incident groups.
- [ ] Each incident receives a risk score.
- [ ] Supporting evidence is visible.
- [ ] Attack timelines are generated.
- [ ] Dashboard displays the results.
- [ ] Errors are handled gracefully.
- [ ] The end-to-end demonstration works without requiring an external AI service.

## 10. Future Enhancements

The following features are outside the initial MVP:

- Live SIEM integrations.
- Real-time alert streaming.
- Threat intelligence enrichment.
- Advanced machine learning-based correlation.
- Analyst feedback and model evaluation.
- Automated incident reporting.
- Enterprise authentication.
- Multi-tenant architecture.

## 11. Assumptions and Constraints

1. The project has a short development window ending on 30 December 2026.
2. CIC-IDS2017 will be the initial dataset.
3. The MVP will primarily operate on uploaded historical data.
4. Correlation and risk scoring will be deterministic and explainable.
5. LLM integration is optional.
6. The application is a demonstration prototype, not a production security monitoring service.
7. Dataset labels, where available, will be used for evaluation and not treated as proof that the correlation engine independently detected an attack.

## 12. Requirement Traceability Matrix

| PRD Feature | SRS Requirement | Verification |
|---|---|---|
| Alert ingestion | FR-01 | Upload test |
| Data preprocessing | FR-02 | Unit test |
| Alert correlation | FR-03 | Correlation test |
| Incident generation | FR-04 | Integration test |
| Risk prioritisation | FR-05 | Scoring test |
| Attack story | FR-06 | Timeline test |
| Evidence explanation | FR-07 | Evidence validation |
| Dashboard | FR-08 | UI test |
| AI summary | FR-09 | Optional integration test |

---

## DOCUMENT APPROVAL

**Prepared By:** Project Development Team  
**Project:** AlertStory – C2  
**Document Version:** 1.0  
**Status:** Initial Draft for Team Review

**Note:** All proposed implementation details, thresholds, interfaces and targets are subject to team review and technical validation before being treated as final requirements.