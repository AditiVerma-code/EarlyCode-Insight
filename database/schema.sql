CREATE TABLE IF NOT EXISTS students (
    id SERIAL PRIMARY KEY,
    student_code VARCHAR(64) UNIQUE NOT NULL,
    full_name VARCHAR(120) NOT NULL,
    cohort VARCHAR(64) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS engagement_events (
    id SERIAL PRIMARY KEY,
    student_code VARCHAR(64) NOT NULL REFERENCES students(student_code) ON DELETE CASCADE,
    week_index INTEGER NOT NULL CHECK (week_index >= 1),
    coding_sessions INTEGER NOT NULL DEFAULT 0,
    submission_lag_hours DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    test_pass_ratio DOUBLE PRECISION NOT NULL CHECK (test_pass_ratio >= 0.0 AND test_pass_ratio <= 1.0),
    streak_days INTEGER NOT NULL DEFAULT 0,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS prediction_logs (
    id SERIAL PRIMARY KEY,
    student_code VARCHAR(64) NOT NULL,
    risk_score DOUBLE PRECISION NOT NULL,
    risk_label VARCHAR(24) NOT NULL,
    latency_ms DOUBLE PRECISION NOT NULL,
    features_json JSONB NOT NULL,
    top_drivers_json JSONB NOT NULL,
    predicted_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_events_student_week ON engagement_events(student_code, week_index);
CREATE INDEX IF NOT EXISTS idx_pred_logs_student ON prediction_logs(student_code, predicted_at DESC);
