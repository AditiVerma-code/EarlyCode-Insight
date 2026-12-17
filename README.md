<div align="center">

# 🎓 EarlyCode Insight — Student At-Risk Detection System

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-Random%20Forest-F7931E?logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev/)

*Predictive student engagement analytics platform transforming raw LMS/coding activity logs from PostgreSQL into sequence-level behavioral features, serving low-latency **Random Forest** risk predictions and an interactive **React** instructor intervention dashboard.*

</div>

---

## 🏗️ Architecture

```mermaid
flowchart LR
    LMS["Raw Student Engagement Logs<br/>(Commits, IDE Sessions, Quiz Scores)"] -->|POST /api/v1/ingest| Clean["Data Cleaning & Sequence<br/>Feature Transformer"]
    PG[("PostgreSQL<br/>students / engagement_events / prediction_logs")] <--> Clean
    Clean -->|Sequence Features| RF["Scikit-Learn Random Forest<br/>Risk Classifier"]
    RF -->|Low-Latency JSON + Validation| API["FastAPI REST Service"]
    API -->|Audit Log| PG
    API -->|Cohort Risk & Drivers| React["Interactive React Instructor Dashboard"]
```

---

## 🔬 Sequence-Level Feature Engineering

Raw timestamped engagement events are cleaned (deduplicating malformed rows, clamping out-of-range test pass scores, sorting chronologically per student) and transformed into sequence-level indicators:

| Feature | Definition | Early-Intervention Signal |
|---|---|---|
| `rolling_activity_velocity` | Recent vs baseline weekly coding/submission sessions | Detects sudden engagement drop-off |
| `submission_lag_hours_avg` | Mean delay relative to assignment deadlines | Flags mounting deadline slippage |
| `streak_decay_ratio` | Drop from peak consecutive active days to current streak | Identifies waning momentum |
| `test_pass_rate_slope` | Linear trend of automated unit-test pass ratios across sequence | Captures conceptual struggle early |
| `days_since_last_active` | Recency gap from latest coding/LMS event | Triggers immediate instructor outreach |

---

## 📂 Project Structure

```text
EarlyCode-Insight/
├── backend/
│   ├── app/
│   │   ├── db.py                       # SQLAlchemy PostgreSQL / SQLite session manager
│   │   ├── models.py                   # Student, EngagementEvent, PredictionLog ORM tables
│   │   ├── schemas.py                  # Strict Pydantic v2 input/output contracts
│   │   ├── features/sequence_builder.py # Data cleaning & sequence-level feature extractor
│   │   ├── ml/trainer.py               # RandomForestClassifier training & calibrated scoring
│   │   ├── routers/predictions.py      # /ingest, /predict, /dashboard/summary endpoints
│   │   └── main.py                     # FastAPI app + automated error handling
│   ├── requirements.txt
│   └── tests/test_earlycode_api.py     # Pytest suite for cleaning, RF inference & DB logging
├── frontend/                           # React + Vite instructor intervention dashboard
│   ├── src/components/
│   │   ├── RiskChart.jsx               # Risk tier & feature contribution bars
│   │   └── StudentTable.jsx            # Filterable at-risk cohort & intervention table
│   └── src/App.jsx
├── database/schema.sql                 # PostgreSQL tables & indexes
└── docker-compose.yml
```

---

## 🚀 Quickstart

### Backend & Tests
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest -v
uvicorn app.main:app --reload
```

### Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```

---

## 🔌 REST Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Service readiness & model status |
| `POST` | `/api/v1/ingest` | Clean & store batch student engagement events |
| `POST` | `/api/v1/predict` | Compute sequence features & run Random Forest risk prediction (logged to DB) |
| `GET` | `/api/v1/dashboard/summary` | Cohort KPIs, risk distribution & at-risk student list |
| `GET` | `/api/v1/students/{student_id}/logs` | Historical prediction logs for a student |
