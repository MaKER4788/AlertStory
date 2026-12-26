# ALERTSTORY
## Product Requirements Document (PRD) & Software Requirements Specification (SRS)

**Project:** C2 – The Alerts Nobody Opens  
**Product Name:** AlertStory (Working Name)  
**Version:** 1.0 – Draft  
**Date:** 26 December 2026  
**Target Submission:** 30 December 2026  
**Category:** Cybersecurity / Security Operations  
**Dataset:** CIC-IDS2017

---

# PART A — PRODUCT REQUIREMENTS DOCUMENT (PRD)

## 1. Executive Summary

AlertStory is a cybersecurity alert correlation and incident prioritisation platform designed to help security analysts investigate large volumes of security alerts efficiently.

Traditional security monitoring systems generate numerous individual alerts, making it difficult for analysts to identify relationships between events and recognise potentially coordinated attacks.

AlertStory addresses this challenge by correlating related alerts, organising them into chronological attack stories, assigning explainable risk scores, and presenting supporting evidence through a centralised dashboard.

The objective is to transform disconnected security alerts into understandable, prioritised security incidents.

## 2. Problem Statement

Security analysts often receive more security alerts than they can manually investigate.

Consequently:
- Important security alerts may remain uninvestigated.
- Related alerts are viewed as independent events.
- Identifying patterns across multiple events takes time.
- Analysts struggle to prioritise incidents.
- Investigation requires manually connecting evidence from different alerts.

**Core problem:** How might we transform large volumes of disconnected security alerts into prioritised, evidence-backed attack stories?

## 3. Product Vision

To build an intelligent security investigation assistant that reduces alert fatigue by connecting related events and presenting security incidents as understandable attack stories.

## 4. Target Users

### Primary User: Security Analyst
- Monitors incoming security alerts.
- Investigates suspicious activities.
- Needs to identify high-priority incidents.
- Requires evidence to support investigation decisions.

### Secondary User: Security Administrator
- Reviews security incidents.
- Monitors overall security activity.
- Evaluates incident severity and investigation status.

## 5. Product Objectives

1. Reduce the complexity of investigating disconnected alerts.
2. Automatically identify relationships between security events.
3. Generate chronological incident timelines.
4. Prioritise incidents based on explainable risk scores.
5. Provide supporting evidence for every incident classification.
6. Present investigation results through an intuitive dashboard.

## 6. Proposed Solution

AlertStory will consist of five primary components:

### 6.1 Alert Ingestion
Import security event records from the CIC-IDS2017 dataset in CSV format.

### 6.2 Alert Correlation Engine
Identify relationships between events using configurable correlation rules, including:
- Time proximity.
- Shared source or destination identifiers.
- Similar event characteristics.
- Related network activity.

### 6.3 Attack Story Generator
Combine related events into a chronological incident narrative.

### 6.4 Risk Prioritisation Engine
Calculate incident risk scores and assign severity levels.

### 6.5 Evidence-Based Incident Dashboard
Display:
- Incident summary.
- Risk score.
- Severity.
- Related alerts.
- Event timeline.
- Supporting evidence.
- Suggested investigation priority.

## 7. Functional Scope

| ID | Feature | Priority |
|---|---|---|
| F01 | CSV alert ingestion | Must Have |
| F02 | Data preprocessing | Must Have |
| F03 | Alert correlation | Must Have |
| F04 | Incident grouping | Must Have |
| F05 | Risk scoring | Must Have |
| F06 | Attack story timeline | Must Have |
| F07 | Evidence explanation | Must Have |
| F08 | Dashboard visualisation | Must Have |
| F09 | AI-generated summaries | Should Have |
| F10 | Incident filtering | Should Have |
| F11 | Export incident report | Could Have |

## 8. Non-Functional Product Requirements

- Usability: Simple interface suitable for security analysts.
- Explainability: Every risk score must have supporting reasons.
- Reliability: Invalid records must not crash the entire processing workflow.
- Performance: Processing should be suitable for the selected hackathon dataset and demo environment.
- Scalability: Architecture should allow future integration with additional alert sources.
- Security: Uploaded datasets and generated reports should be handled responsibly.

## 9. Out of Scope

The initial hackathon MVP will NOT include:

- Live network packet monitoring.
- Production SIEM replacement.
- Automatic blocking of network traffic.
- Automatic endpoint isolation.
- Production-grade threat intelligence integrations.
- Enterprise authentication and role management.
- Guaranteed identification of previously unknown attacks.

These capabilities may be considered in future versions.

## 10. Success Metrics

| Metric | Target |
|---|---|
| Dataset ingestion | Successful CSV processing |
| Incident grouping | Demonstrate related-event grouping |
| Risk prioritisation | Every generated incident receives a score |
| Explainability | Every score has supporting evidence |
| Timeline generation | Chronological event display |
| Demo reliability | Complete end-to-end demonstration |

The targets above are MVP acceptance goals, not claims of independently validated detection accuracy.

## 11. MVP Deliverables

1. Working web dashboard.
2. Dataset ingestion module.
3. Alert correlation engine.
4. Risk scoring module.
5. Incident story generation.
6. Evidence visualisation.
7. Final demonstration.

---

