import React from "react";

function badgeClass(label) {
  if (label === "HIGH_RISK") return "badge badge-high";
  if (label === "MEDIUM_RISK") return "badge badge-med";
  return "badge badge-low";
}

export default function StudentTable({ students, filterRisk, onFlagIntervention }) {
  const visible = students.filter((s) => filterRisk === "ALL" || s.risk_label === filterRisk);
  return (
    <div className="card">
      <h3 style={{ marginTop: 0 }}>Student Early-Intervention Roster</h3>
      <table>
        <thead>
          <tr>
            <th>Student</th>
            <th>Cohort</th>
            <th>Risk Score</th>
            <th>Status</th>
            <th>Primary Drivers</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          {visible.map((s) => (
            <tr key={s.student_code}>
              <td>
                <strong>{s.full_name}</strong>
                <div style={{ fontSize: "0.8rem", color: "#94a3b8" }}>{s.student_code}</div>
              </td>
              <td>{s.cohort}</td>
              <td>{s.risk_score !== null ? `${(s.risk_score * 100).toFixed(1)}%` : "—"}</td>
              <td>
                <span className={badgeClass(s.risk_label)}>{s.risk_label}</span>
              </td>
              <td style={{ fontSize: "0.85rem", color: "#cbd5e1" }}>
                {(s.top_drivers || [])
                  .slice(0, 2)
                  .map((d) => `${d.feature}: ${d.value}`)
                  .join(" | ") || "Awaiting prediction"}
              </td>
              <td>
                <button
                  onClick={() => onFlagIntervention(s.student_code)}
                  style={{
                    background: "#2563eb",
                    color: "#fff",
                    border: "none",
                    borderRadius: 6,
                    padding: "0.35rem 0.7rem",
                    cursor: "pointer",
                  }}
                >
                  Schedule Check-in
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
