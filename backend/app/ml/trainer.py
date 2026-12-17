from __future__ import annotations

import numpy as np
from sklearn.ensemble import RandomForestClassifier

from app.features.sequence_builder import FEATURE_ORDER


class AtRiskRandomForestService:
    """Deterministic Random Forest predictor trained on sequence-level student cohorts."""

    def __init__(self) -> None:
        self.model = self._train_reference_model()

    def _train_reference_model(self) -> RandomForestClassifier:
        rng = np.random.default_rng(42)
        n = 400
        # Healthy engaged students
        healthy = np.column_stack(
            [
                rng.uniform(0.8, 1.5, n // 2),
                rng.uniform(0.0, 12.0, n // 2),
                rng.uniform(0.0, 0.3, n // 2),
                rng.uniform(0.68, 0.98, n // 2),
                rng.uniform(-0.02, 0.08, n // 2),
                rng.integers(0, 1, n // 2),
            ]
        )
        # At-risk disengaged students
        at_risk = np.column_stack(
            [
                rng.uniform(0.1, 0.65, n // 2),
                rng.uniform(18.0, 72.0, n // 2),
                rng.uniform(0.5, 1.0, n // 2),
                rng.uniform(0.15, 0.55, n // 2),
                rng.uniform(-0.15, -0.01, n // 2),
                rng.integers(1, 4, n // 2),
            ]
        )
        X = np.vstack([healthy, at_risk])
        y = np.array([0] * (n // 2) + [1] * (n // 2))
        clf = RandomForestClassifier(n_estimators=80, max_depth=6, random_state=42)
        clf.fit(X, y)
        return clf

    def predict(self, features: dict[str, float]) -> tuple[float, str, list[dict[str, float | str]]]:
        vec = np.array([[features[k] for k in FEATURE_ORDER]], dtype=float)
        prob_at_risk = float(self.model.predict_proba(vec)[0][1])
        if prob_at_risk >= 0.65:
            label = "HIGH_RISK"
        elif prob_at_risk >= 0.35:
            label = "MEDIUM_RISK"
        else:
            label = "LOW_RISK"

        importances = self.model.feature_importances_
        drivers = sorted(
            [
                {
                    "feature": fname,
                    "value": round(features[fname], 4),
                    "importance": round(float(imp), 4),
                }
                for fname, imp in zip(FEATURE_ORDER, importances)
            ],
            key=lambda d: float(d["importance"]),
            reverse=True,
        )[:4]
        return round(prob_at_risk, 4), label, drivers


rf_service = AtRiskRandomForestService()
