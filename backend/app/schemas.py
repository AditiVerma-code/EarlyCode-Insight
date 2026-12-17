from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class EngagementEventIn(BaseModel):
    week_index: int = Field(ge=1, le=52)
    coding_sessions: int = Field(ge=0, le=200)
    submission_lag_hours: float = Field(ge=-48.0, le=720.0)
    test_pass_ratio: float = Field(ge=0.0, le=1.0)
    streak_days: int = Field(ge=0, le=7)


class StudentIngestIn(BaseModel):
    student_code: str = Field(min_length=2, max_length=64)
    full_name: str = Field(min_length=2, max_length=120)
    cohort: str = Field(default="CS-2026", min_length=2, max_length=64)
    events: list[EngagementEventIn] = Field(min_length=1)


class PredictRequest(BaseModel):
    student_code: str = Field(min_length=2, max_length=64)
    events: Optional[list[EngagementEventIn]] = None


class PredictResponse(BaseModel):
    student_code: str
    risk_score: float
    risk_label: str
    latency_ms: float
    sequence_features: dict[str, float]
    top_drivers: list[dict[str, float | str]]


class PredictionLogOut(BaseModel):
    id: int
    student_code: str
    risk_score: float
    risk_label: str
    latency_ms: float
    predicted_at: datetime

    model_config = {"from_attributes": True}
