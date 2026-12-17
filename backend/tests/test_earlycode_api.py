from __future__ import annotations

from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

import app.db as db_mod
from app.db import Base, build_engine
from app.main import app


def _setup_client(tmp_path) -> TestClient:
    engine = build_engine(f"sqlite:///{tmp_path / 'earlycode_test.db'}")
    db_mod.engine = engine
    db_mod.SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        s = db_mod.SessionLocal()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[db_mod.get_db] = override_get_db
    return TestClient(app)


def test_ingest_sequence_transform_predict_and_db_log(tmp_path) -> None:
    client = _setup_client(tmp_path)

    # Disengaged student sequence (out-of-order weeks to verify chronological cleaning)
    resp = client.post(
        "/api/v1/ingest",
        json={
            "student_code": "STU-104",
            "full_name": "Rohan Sharma",
            "cohort": "CS-2026",
            "events": [
                {"week_index": 4, "coding_sessions": 0, "submission_lag_hours": 48.0, "test_pass_ratio": 0.2, "streak_days": 0},
                {"week_index": 1, "coding_sessions": 6, "submission_lag_hours": 2.0, "test_pass_ratio": 0.85, "streak_days": 5},
                {"week_index": 3, "coding_sessions": 1, "submission_lag_hours": 30.0, "test_pass_ratio": 0.35, "streak_days": 1},
                {"week_index": 2, "coding_sessions": 3, "submission_lag_hours": 14.0, "test_pass_ratio": 0.6, "streak_days": 2},
            ],
        },
    )
    assert resp.status_code == 201

    pred = client.post("/api/v1/predict", json={"student_code": "STU-104"})
    assert pred.status_code == 200
    body = pred.json()
    assert body["risk_label"] == "HIGH_RISK"
    assert body["risk_score"] >= 0.65
    assert body["sequence_features"]["inactive_weeks_count"] == 1.0
    assert body["sequence_features"]["test_pass_rate_slope"] < 0.0

    # Verify structured DB logging & dashboard summary
    logs = client.get("/api/v1/students/STU-104/logs")
    assert logs.status_code == 200
    assert len(logs.json()) == 1

    summary = client.get("/api/v1/dashboard/summary")
    assert summary.status_code == 200
    assert summary.json()["high_risk_count"] == 1
