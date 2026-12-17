import React, { useEffect, useState } from "react";
import RiskChart from "./components/RiskChart.jsx";
import StudentTable from "./components/StudentTable.jsx";

const SAMPLE_FALLBACK = {
  total_students: 3,
  high_risk_count: 1,
  students: [
    {
      student_code: "STU-104",
      full_name: "Rohan Sharma",
      cohort: "CS-2026",
      risk_score: 0.89,
      risk_label: "HIGH_RISK",
      top_drivers: [
        { feature: "rolling_activity_velocity", value: 0.14 },
        { feature: "submission_lag_hours_avg", value: 31.2 },
      ],
    },
    {
      student_code: "STU-108",
      full_name: "Meera Nair",
      cohort: "CS-2026",
      risk_score: 0.44,
      risk_label: "MEDIUM_RISK",
      top_drivers: [
        { feature: "streak_decay_ratio", value: 0.5 },
        { feature: "test_pass_rate_mean", value: 0.61 },
      ],
    },
    {
      student_code: "STU-112",
      full_name: "Ananya Verma",
      cohort: "CS-2026",
      risk_score: 0.08,
      risk_label: "LOW_RISK",
      top_drivers: [
        { feature: "rolling_activity_velocity", value: 1.18 },
        { feature: "test_pass_rate_mean", value: 0.92 },
      ],
    },
  ],
};

export default function App() {
  const [summary, setSummary] = useState(SAMPLE_FALLBACK);
  const [filterRisk, setFilterRisk] = useState("ALL");
  const [notice, setNotice] = useState("");
  const apiBase = import.meta.env.VITE_API_URL || "http://localhost:8000";

  useEffect(() => {
    fetch(`${apiBase}/api/v1/dashboard/summary`)
      .then((res) => (res.ok ? res.json() : Promise.reject()))
      .then((data) => {
        if (data.students && data.students.length > 0) setSummary(data);
      })
      .catch(() => {
        // Keep illustrative fallback sample when backend API is offline
      });
  }, [apiBase]);

  return (
    <div className="container">
      <div className="header">
        <div>
          <h1 style={{ margin: 0 }}>EarlyCode Insight</h1>
          <p style={{ color: "#94a3b8", margin: "0.25rem 0 0" }}>
            Random Forest Sequence Engagement & Early-Intervention Dashboard
          </p>
        </div>
        <select
          value={filterRisk}
          onChange={(e) => setFilterRisk(e.target.value)}
          style={{ padding: "0.5rem 0.75rem", borderRadius: 8, background: "#1e293b", color: "#fff" }}
        >
          <option value="ALL">All Risk Levels</option>
          <option value="HIGH_RISK">High Risk Only</option>
          <option value="MEDIUM_RISK">Medium Risk Only</option>
          <option value="LOW_RISK">Low Risk Only</option>
        </select>
      </div>

      {notice && (
        <div className="card" style={{ marginBottom: "1rem", borderColor: "#38bdf8" }}>
          {notice}
        </div>
      )}

      <div className="kpi-grid">
        <div className="card">
          <div>Tracked Students</div>
          <div className="kpi-value">{summary.total_students}</div>
        </div>
        <div className="card">
          <div>High-Risk Accounts</div>
          <div className="kpi-value" style={{ color: "#fca5a5" }}>
            {summary.high_risk_count}
          </div>
        </div>
        <div className="card">
          <div>Model Engine</div>
          <div className="kpi-value" style={{ fontSize: "1.25rem", marginTop: "0.65rem" }}>
            Random Forest (6 Seq Features)
          </div>
        </div>
      </div>

      <RiskChart students={summary.students} />
      <StudentTable
        students={summary.students}
        filterRisk={filterRisk}
        onFlagIntervention={(code) =>
          setNotice(`Flagged ${code} for instructor early-intervention outreach.`)
        }
      />
    </div>
  );
}
