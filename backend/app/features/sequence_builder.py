from __future__ import annotations

from typing import Sequence

import numpy as np

FEATURE_ORDER = [
    "rolling_activity_velocity",
    "submission_lag_hours_avg",
    "streak_decay_ratio",
    "test_pass_rate_mean",
    "test_pass_rate_slope",
    "inactive_weeks_count",
]


def clean_and_build_sequence_features(events: Sequence[dict]) -> dict[str, float]:
    """Clean historical engagement records (dedupe weeks, sort chronologically) into sequence features."""
    if not events:
        raise ValueError("Cannot build sequence features from empty engagement events.")

    # Deduplicate by week_index keeping latest clean values, then sort chronologically
    by_week: dict[int, dict] = {}
    for ev in events:
        wk = int(ev["week_index"])
        by_week[wk] = {
            "week_index": wk,
            "coding_sessions": max(0, int(ev.get("coding_sessions", 0))),
            "submission_lag_hours": max(0.0, float(ev.get("submission_lag_hours", 0.0))),
            "test_pass_ratio": float(np.clip(float(ev.get("test_pass_ratio", 0.0)), 0.0, 1.0)),
            "streak_days": int(np.clip(int(ev.get("streak_days", 0)), 0, 7)),
        }

    ordered = [by_week[k] for k in sorted(by_week)]
    sessions = np.array([r["coding_sessions"] for r in ordered], dtype=float)
    lags = np.array([r["submission_lag_hours"] for r in ordered], dtype=float)
    pass_rates = np.array([r["test_pass_ratio"] for r in ordered], dtype=float)
    streaks = np.array([r["streak_days"] for r in ordered], dtype=float)

    mid = max(1, len(sessions) // 2)
    early_mean = float(np.mean(sessions[:mid])) + 0.5
    recent_mean = float(np.mean(sessions[mid:])) if len(sessions) > 1 else float(sessions[-1])
    velocity = round(recent_mean / early_mean, 4)

    peak_streak = max(1.0, float(np.max(streaks)))
    streak_decay = round(float(peak_streak - streaks[-1]) / peak_streak, 4)

    if len(pass_rates) >= 2:
        x = np.arange(len(pass_rates), dtype=float)
        slope = float(np.polyfit(x, pass_rates, 1)[0])
    else:
        slope = 0.0

    inactive_weeks = float(np.sum(sessions == 0))

    return {
        "rolling_activity_velocity": velocity,
        "submission_lag_hours_avg": round(float(np.mean(lags)), 4),
        "streak_decay_ratio": streak_decay,
        "test_pass_rate_mean": round(float(np.mean(pass_rates)), 4),
        "test_pass_rate_slope": round(slope, 4),
        "inactive_weeks_count": inactive_weeks,
    }
