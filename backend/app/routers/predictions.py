from __future__ import annotations

import time
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.features.sequence_builder import clean_and_build_sequence_features
from app.ml.trainer import rf_service
from app.models import EngagementEvent, PredictionLog, Student
from app.schemas import (
    PredictRequest,
    PredictResponse,
    PredictionLogOut,
    StudentIngestIn,
)

router = APIRouter(prefix="/api/v1", tags=["earlycode"])


@router.post("/ingest", status_code=201)
def ingest_student_events(body: StudentIngestIn, db: Session = Depends(get_db)) -> dict[str, Any]:
    student = db.scalar(select(Student).where(Student.student_code == body.student_code))
    if not student:
        student = Student(
            student_code=body.student_code, full_name=body.full_name, cohort=body.cohort
        )
        db.add(student)
        db.flush()

    for ev in body.events:
        db.add(
            EngagementEvent(
                student_code=body.student_code,
                week_index=ev.week_index,
                coding_sessions=ev.coding_sessions,
                submission_lag_hours=ev.submission_lag_hours,
                test_pass_ratio=ev.test_pass_ratio,
                streak_days=ev.streak_days,
            )
        )
    db.commit()
    return {"student_code": body.student_code, "ingested_events": len(body.events)}


@router.post("/predict", response_model=PredictResponse)
def predict_student_risk(body: PredictRequest, db: Session = Depends(get_db)) -> PredictResponse:
    t0 = time.perf_counter()
    if body.events:
        event_dicts = [e.model_dump() for e in body.events]
    else:
        rows = list(
            db.scalars(
                select(EngagementEvent)
                .where(EngagementEvent.student_code == body.student_code)
                .order_by(EngagementEvent.week_index.asc())
            )
        )
        if not rows:
            raise HTTPException(
                status_code=404,
                detail=f"No engagement events found for student '{body.student_code}'.",
            )
        event_dicts = [
            {
                "week_index": r.week_index,
                "coding_sessions": r.coding_sessions,
                "submission_lag_hours": r.submission_lag_hours,
                "test_pass_ratio": r.test_pass_ratio,
                "streak_days": r.streak_days,
            }
            for r in rows
        ]

    seq_features = clean_and_build_sequence_features(event_dicts)
    score, label, drivers = rf_service.predict(seq_features)
    latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)

    db.add(
        PredictionLog(
            student_code=body.student_code,
            risk_score=score,
            risk_label=label,
            latency_ms=latency_ms,
            features_json=seq_features,
            top_drivers_json=drivers,
        )
    )
    db.commit()

    return PredictResponse(
        student_code=body.student_code,
        risk_score=score,
        risk_label=label,
        latency_ms=latency_ms,
        sequence_features=seq_features,
        top_drivers=drivers,
    )


@router.get("/dashboard/summary")
def dashboard_summary(db: Session = Depends(get_db)) -> dict[str, Any]:
    students = list(db.scalars(select(Student)))
    logs = list(
        db.scalars(select(PredictionLog).order_by(PredictionLog.predicted_at.desc()))
    )
    latest_by_student: dict[str, PredictionLog] = {}
    for log in logs:
        if log.student_code not in latest_by_student:
            latest_by_student[log.student_code] = log

    roster = []
    for st in students:
        latest = latest_by_student.get(st.student_code)
        roster.append(
            {
                "student_code": st.student_code,
                "full_name": st.full_name,
                "cohort": st.cohort,
                "risk_score": latest.risk_score if latest else None,
                "risk_label": latest.risk_label if latest else "UNSCORED",
                "top_drivers": latest.top_drivers_json if latest else [],
            }
        )
    high_risk_count = sum(1 for r in roster if r["risk_label"] == "HIGH_RISK")
    return {
        "total_students": len(roster),
        "high_risk_count": high_risk_count,
        "students": roster,
    }


@router.get("/students/{student_code}/logs", response_model=list[PredictionLogOut])
def get_student_prediction_logs(
    student_code: str, db: Session = Depends(get_db)
) -> list[PredictionLog]:
    return list(
        db.scalars(
            select(PredictionLog)
            .where(PredictionLog.student_code == student_code)
            .order_by(PredictionLog.id.desc())
        )
    )
