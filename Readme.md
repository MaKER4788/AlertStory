# AlertStory

Cybersecurity alert correlation platform that converts disconnected security events into prioritised, explainable attack stories using the CIC-IDS2017 dataset.

**Target submission:** 30 December 2026 | **Status:** MVP in development

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React + Vite + Tailwind CSS |
| Visualisation | Recharts |
| Backend | Python + FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Data processing | Pandas + NumPy |
| Optional AI | NVIDIA NIM |
| Dataset | CIC-IDS2017 |

## Directory structure

```
AlertStory/
├── README.md                      # this file
├── docs/                          # PRD, SRS, backend schema, implementation plan
│   ├── PRD.md
│   ├── SRS.md
│   ├── BACKEND_SCHEMA.md
│   └── IMPLEMENTATION _PLAN.md
├── backend/                       # FastAPI + SQLAlchemy + Pandas
│   ├── docker-compose.yml         # PostgreSQL (reproducible, not committed credentials)
│   ├── .env.example               # copy to .env and fill in real values
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py                # FastAPI app + CORS + routers
│   │   ├── config/                # settings (pydantic, env-driven)
│   │   ├── database/              # connection, base
│   │   ├── models/                # SQLAlchemy models (PostgreSQL)
│   │   ├── schemas/               # Pydantic API schemas
│   │   ├── routers/               # API route stubs
│   │   ├── services/              # ingestion, preprocessing, correlation, risk_scoring, ...
│   │   └── utils/                 # validators
│   ├── uploads/                   # raw CSV dataset storage (gitignored)
│   └── tests/                     # pytest unit tests
└── frontend/                      # React + Vite + Tailwind
    ├── package.json
    ├── vite.config.js
    ├── tailwind.config.js
    ├── postcss.config.js
    ├── index.html
    └── src/
        ├── main.tsx
        ├── App.tsx                # router shell
        ├── index.css
        ├── services/              # API client
        ├── pages/                 # Dashboard, IncidentList, IncidentDetail, Upload
        └── components/
```

## Dataset (CIC-IDS2017)

A genuine CIC-IDS2017 sample was downloaded for local development and its columns inspected before writing ingestion code.

- **File:** `backend/uploads/sample_network_flows.csv` (7.8 MB, 10,000 rows, 72 columns)
- **Source mirror:** https://github.com/ssam18/zta-federated-learning (raw/network_flows.csv)
- **Original source:** Canadian Institute for Cybersecurity (CIC), UNB — https://www.unb.ca/cic/datasets/ids-2017.html
  > Note: the official CIC download requires a registration form. The sample above is a public mirror used for development only; replace it with the official dataset for the final demo.

**Actual columns observed** (from the inspected file):

`Flow ID, Src IP, Src Port, Dst IP, Dst Port, Protocol, Timestamp, Flow Duration, Tot Fwd Pkts, Tot Bwd Pkts, TotLen Fwd Pkts, TotLen Bwd Pkts, Fwd Pkt Len Max, Fwd Pkt Len Min, Fwd Pkt Len Mean, Fwd Pkt Len Std, Bwd Pkt Len Max, Bwd Pkt Len Min, Bwd Pkt Len Mean, Bwd Pkt Len Std, Flow Byts/s, Flow Pkts/s, Flow IAT Mean, Flow IAT Std, Flow IAT Max, Flow IAT Min, Fwd IAT Tot, Fwd IAT Mean, Bwd IAT Tot, Bwd IAT Mean, Fwd PSH Flags, Bwd PSH Flags, Fwd URG Flags, Bwd URG Flags, Fwd Header Len, Bwd Header Len, Fwd Pkts/s, Bwd Pkts/s, Pkt Len Min, Pkt Len Max, Pkt Len Mean, Pkt Len Std, Pkt Len Var, FIN Flag Cnt, SYN Flag Cnt, RST Flag Cnt, PSH Flag Cnt, ACK Flag Cnt, URG Flag Cnt, CWE Flag Count, ECE Flag Cnt, Down/Up Ratio, Pkt Size Avg, Fwd Seg Size Avg, Bwd Seg Size Avg, Subflow Fwd Pkts, Subflow Fwd Byts, Subflow Bwd Pkts, Subflow Bwd Byts, Init Fwd Win Byts, Init Bwd Win Byts, Fwd Act Data Pkts, Fwd Seg Size Min, Active Mean, Active Std, Active Max, Active Min, Idle Mean, Idle Std, Idle Max, Idle Min, Label`

**Label distribution in sample:** BENIGN 7090, DoS Hulk 984, DDoS 761, PortScan 689, Bot 476.

> The ingestion module maps these real headers (`Src IP` → `source_ip`, etc.) to internal model fields. Do not hardcode column names — validate required columns against whatever CSV is uploaded (FR-01/FR-02).

## Setup

### 1. PostgreSQL (Docker Compose)

```bash
cd backend
cp .env.example .env
# edit .env with your own values — never commit real credentials
docker compose up -d
```

Docker is not installed on this machine. Install Docker Desktop, then run the command above. The `docker-compose.yml` is committed for reproducibility.

### 2. Backend

```bash
cd backend
python -m pip install -r requirements.txt
python -m pytest tests/          # 13 tests pass
uvicorn app.main:app --reload    # API on http://localhost:8000
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev                      # dev server on http://localhost:5173
```

The Vite dev server proxies `/api` to `http://localhost:8000`.

## Development status (Phase 2 — Foundation, complete)

- [x] backend/ and frontend/ directory structure
- [x] FastAPI skeleton + CORS configuration
- [x] React + Vite + Tailwind setup
- [x] SQLAlchemy models designed for PostgreSQL (6 tables + relationships)
- [x] CIC-IDS2017 sample downloaded; actual columns inspected
- [x] .env.example + README
- [x] Initial backend tests (13 passing: preprocessing, correlation, risk scoring, ingestion)

Next: Phase 3 — dataset ingestion, preprocessing, alert correlation, incident generation, risk scoring, evidence generation.
my first change 