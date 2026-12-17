import React from "react";

export default function RiskChart({ students }) {
  return (
    <div className="card" style={{ marginBottom: "1.5rem" }}>
      <h3 style={{ marginTop: 0 }}>Cohort At-Risk Probability Distribution</h3>
      {students.map((st) => {
        const pct = Math.round((st.risk_score || 0) * 100);
        return (
          <div className="bar-row" key={st.student_code}>
            <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.9rem" }}>
              <span>{st.full_name} ({st.student_code})</span>
              <span>{pct}% risk</span>
            </div>
            <div className="bar-track">
              <div className="bar-fill" style={{ width: `${pct}%` }} />
            </div>
          </div>
        );
      })}
    </div>
  );
}
