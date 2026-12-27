# AlertStory — Product requirements

## Product goal
Help security analysts turn disconnected flow/alert records into prioritized, explainable incident groups and chronological attack stories. This is a demonstration prototype, not a production SIEM or validated detection system.

## Users and scope
Primary user is a security analyst; secondary user is a security administrator. MVP is single-user and has no role-based access control. The login screen is a clearly labeled demo-access transition, not real authentication. No live packet monitoring, automated blocking, endpoint isolation, threat-intelligence integration, or required LLM service.

## Required pages
1. Landing/introduction describing the problem and workflow.
2. Demo login page with transparent prototype access.
3. Security overview with alert/incident/severity metrics, interactive charts, prioritized incidents, and a recent activity timeline.
4. Incident management with search, severity filtering, and sorting.
5. Incident detail with a 0–100 prioritization score, severity, actual-record evidence, scoring factors, associated events, and navigation.
6. Chronological attack-story timeline with inspectable event details.
7. CIC-IDS2017 CSV upload with validation, normalization/preprocessing status, invalid-row reporting, deterministic correlation, incident grouping, and local clear/reset.
8. Security analytics with severity/risk distribution and trend summaries.
9. Help and privacy policy pages, linked throughout the site.

## Functional requirements
- The demo loads representative, explicitly synthetic records until a CSV is selected.
- Accept non-empty `.csv` files; parse quoted cells, normalize headers, tolerate BOM, reject unreadable/empty inputs with actionable errors, and report invalid rows without aborting all valid records.
- Support common CIC-IDS2017 field variants (`Timestamp`/`Flow Start`, `Source IP`/`Src IP`, `Destination IP`/`Dst IP`, `Label`/`Class`/`Attack`) and identify missing required time/source/destination fields.
- Deterministic correlation groups suspicious records when they share a source/destination endpoint or directed pair within a configurable short time window; unrelated or benign rows are not silently described as confirmed attacks. Preserve original labels where present as dataset annotations, not proof of independent detection.
- Assign a reproducible 0–100 incident priority score from event count, repeated suspicious behavior, temporal proximity, known dataset label/context, and record characteristics; map 0–29 Low, 30–59 Medium, 60–79 High, 80–100 Critical. Score is a priority, not probability.
- Generate explanations only from associated parsed rows and computed correlation/scoring factors. Show label-derived context as such.
- Sort timeline events chronologically; incident list links to stable detail and timeline URLs.
- Search, filter, and sort controls update the displayed dataset. Charts update with the selected dataset where practical.
- Uploaded CSV contents are parsed in the browser and retained only in browser local storage for this prototype. Include a clear-data control and disclose limitations on the privacy page.
- All navigation, upload, filters, sorting, charts, search, collapsible/help actions, and demo access controls must work.
- Keep proposed FastAPI routes in an isolated future-facing adapter; do not fabricate API responses or imply a backend exists.

## Non-functional requirements
- Responsive desktop/tablet/mobile layouts, accessible semantic HTML, keyboard focus, readable contrast, reduced-motion support, and clear validation/error states.
- Modular maintainable files; no framework. Use Chart.js for visualizations, with legible labels and safe handling if the chart library is unavailable.
- Avoid credential or API secret exposure and execute no uploaded content.
- Gracefully report empty datasets, malformed CSV rows, missing columns, invalid timestamps, and analysis errors.
- Do not market demonstration scores or labels as independently validated threat detection accuracy.

## Acceptance checks
- A first-time user can understand the product and enter the demo without credentials.
- Dashboard, incident list, incident detail, timeline, upload, analytics, help, and privacy are reachable with stable URLs and functional navigation.
- A representative valid CSV is processed; invalid input yields useful feedback while retaining valid rows.
- At least one related group shows reproducible risk, severity, actual supporting evidence, and chronological events.
- Risk ranges and thresholds are correct; details explicitly disclaim probability interpretation.
- Search/filter/sort change visible incident results; dashboard/analytics reflect available data.
- Automated engine tests pass, HTTP checks return expected pages and route manifest, and the site preview starts successfully.


## Visual reference update
Use the supplied portfolio screenshot as visual inspiration across the site: a pale gray canvas, fine architectural grid lines, crisp borders, oversized editorial/monospaced display typography, and restrained orange accents. Adapt that visual language to cybersecurity content rather than copying its portfolio copy. Keep every dashboard, list, upload, incident evidence, help, privacy, and demo-access workflow readable, responsive, and intact.
