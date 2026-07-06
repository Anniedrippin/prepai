import { useState, useEffect } from "react";
import { api } from "../services/api";

export default function Report({ sessionId, navigate }) {
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    api.getReport(sessionId)
      .then(setReport)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [sessionId]);

  if (loading) {
    return (
      <div style={{ ...styles.bg, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <p style={{ color: "rgba(255,255,255,0.5)" }}>Loading report...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div style={{ ...styles.bg, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <div style={{ textAlign: "center" }}>
          <p style={{ color: "#f87171" }}>{error}</p>
          <button style={styles.btn} onClick={() => navigate("dashboard")}>Back</button>
        </div>
      </div>
    );
  }

  const score = report.overall_score;
  const scoreColor = score >= 7 ? "#10b981" : score >= 5 ? "#f59e0b" : "#ef4444";
  const scoreLabel = score >= 7 ? "Excellent!" : score >= 5 ? "Good" : "Needs Practice";

  return (
    <div style={styles.bg}>
      <div style={styles.container}>
        <button style={styles.back} onClick={() => navigate("dashboard")}>← Dashboard</button>

        {/* Header */}
        <div style={styles.heroCard}>
          <div style={styles.scoreDisplay}>
            <div style={{ ...styles.bigScore, color: scoreColor }}>
              {score.toFixed(1)}
            </div>
            <div style={{ fontSize: 13, color: "rgba(255,255,255,0.4)" }}>/ 10</div>
            <div style={{ ...styles.scoreLabel, color: scoreColor }}>{scoreLabel}</div>
          </div>
          <div style={styles.heroInfo}>
            <h1 style={styles.heroTitle}>{report.session.job_title}</h1>
            <p style={styles.heroSub}>
              {report.session.experience_level} • {report.session.total_questions} questions •{" "}
              {new Date(report.session.created_at).toLocaleDateString()}
            </p>
            <p style={styles.summary}>{report.summary}</p>
          </div>
        </div>

        {/* Top insights */}
        <div style={styles.insightGrid}>
          <div style={styles.insightCard}>
            <h3 style={{ ...styles.insightTitle, color: "#10b981" }}>✓ Top Strengths</h3>
            {report.top_strengths.map((s, i) => (
              <div key={i} style={styles.insightItem}>• {s}</div>
            ))}
          </div>
          <div style={styles.insightCard}>
            <h3 style={{ ...styles.insightTitle, color: "#f59e0b" }}>↗ Areas to Improve</h3>
            {report.top_improvements.map((s, i) => (
              <div key={i} style={styles.insightItem}>• {s}</div>
            ))}
          </div>
        </div>

        {/* Per-question breakdown */}
        <h2 style={styles.sectionTitle}>Question Breakdown</h2>
        <div style={styles.qList}>
          {report.questions.map((q, i) => {
            const ans = report.answers.find((a) => a.question_id === q.id);
            const sc = ans?.score;
            const scColor = !sc ? "#6b7280" : sc >= 7 ? "#10b981" : sc >= 5 ? "#f59e0b" : "#ef4444";

            return (
              <div key={q.id} style={styles.qCard}>
                <div style={styles.qHeader}>
                  <div style={styles.qNum}>{i + 1}</div>
                  <div style={{ flex: 1 }}>
                    <div style={styles.qMeta}>
                      <span style={styles.qCategory}>{q.category.replace("_", " ")}</span>
                      <span style={styles.qDiff}>{q.difficulty}</span>
                    </div>
                    <p style={styles.qText}>{q.question_text}</p>
                  </div>
                  {sc != null && (
                    <div style={{ ...styles.qScore, color: scColor }}>
                      {sc.toFixed(1)}
                    </div>
                  )}
                </div>

                {ans && (
                  <div style={styles.qBody}>
                    <div style={styles.yourAnswer}>
                      <strong style={{ fontSize: 12, color: "rgba(255,255,255,0.5)", textTransform: "uppercase" }}>
                        Your Answer
                      </strong>
                      <p style={{ margin: "6px 0 0", color: "rgba(255,255,255,0.7)", fontSize: 14, lineHeight: 1.6 }}>
                        {ans.user_answer}
                      </p>
                    </div>
                    <div style={styles.aiFeedback}>
                      <strong style={{ fontSize: 12, color: "rgba(255,255,255,0.5)", textTransform: "uppercase" }}>
                        AI Feedback
                      </strong>
                      <p style={{ margin: "6px 0 0", fontSize: 14, lineHeight: 1.6, color: "rgba(255,255,255,0.8)" }}>
                        {ans.ai_feedback}
                      </p>
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>

        <div style={{ textAlign: "center", marginTop: 40 }}>
          <button style={styles.btn} onClick={() => navigate("setup")}>
            Start Another Interview
          </button>
        </div>
      </div>
    </div>
  );
}

const styles = {
  bg: {
    minHeight: "100vh",
    background: "#0a0a0f",
    color: "#fff",
    fontFamily: "'Inter', system-ui, sans-serif",
    padding: "32px 24px",
  },
  container: { maxWidth: 860, margin: "0 auto" },
  back: {
    background: "none",
    border: "none",
    color: "rgba(255,255,255,0.5)",
    cursor: "pointer",
    fontSize: 14,
    padding: 0,
    marginBottom: 24,
  },
  heroCard: {
    background: "rgba(255,255,255,0.04)",
    border: "1px solid rgba(255,255,255,0.08)",
    borderRadius: 20,
    padding: 32,
    display: "flex",
    gap: 32,
    marginBottom: 24,
    flexWrap: "wrap",
  },
  scoreDisplay: { textAlign: "center", flexShrink: 0 },
  bigScore: { fontSize: 64, fontWeight: 900, lineHeight: 1 },
  scoreLabel: { fontSize: 14, fontWeight: 700, marginTop: 4 },
  heroInfo: { flex: 1 },
  heroTitle: { fontSize: 24, fontWeight: 800, margin: "0 0 8px" },
  heroSub: { color: "rgba(255,255,255,0.4)", fontSize: 13, marginBottom: 16, textTransform: "capitalize" },
  summary: { color: "rgba(255,255,255,0.7)", lineHeight: 1.7, margin: 0, fontSize: 15 },
  insightGrid: { display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16, marginBottom: 32 },
  insightCard: {
    background: "rgba(255,255,255,0.04)",
    border: "1px solid rgba(255,255,255,0.08)",
    borderRadius: 16,
    padding: 20,
  },
  insightTitle: { fontSize: 13, fontWeight: 700, textTransform: "uppercase", marginBottom: 12 },
  insightItem: { color: "rgba(255,255,255,0.7)", fontSize: 14, lineHeight: 1.6, marginBottom: 6 },
  sectionTitle: { fontSize: 20, fontWeight: 700, marginBottom: 16 },
  qList: { display: "flex", flexDirection: "column", gap: 12 },
  qCard: {
    background: "rgba(255,255,255,0.04)",
    border: "1px solid rgba(255,255,255,0.08)",
    borderRadius: 16,
    overflow: "hidden",
  },
  qHeader: { display: "flex", alignItems: "flex-start", gap: 16, padding: 20 },
  qNum: {
    width: 32,
    height: 32,
    background: "rgba(167,139,250,0.2)",
    color: "#a78bfa",
    borderRadius: "50%",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    fontWeight: 700,
    fontSize: 14,
    flexShrink: 0,
  },
  qMeta: { display: "flex", gap: 8, marginBottom: 6 },
  qCategory: {
    fontSize: 11,
    padding: "2px 8px",
    background: "rgba(167,139,250,0.15)",
    color: "#a78bfa",
    borderRadius: 10,
    textTransform: "capitalize",
  },
  qDiff: { fontSize: 11, padding: "2px 8px", background: "rgba(255,255,255,0.05)", borderRadius: 10, color: "rgba(255,255,255,0.4)" },
  qText: { fontSize: 16, fontWeight: 600, margin: 0, lineHeight: 1.4 },
  qScore: { fontSize: 24, fontWeight: 800, flexShrink: 0 },
  qBody: { borderTop: "1px solid rgba(255,255,255,0.06)", padding: 20, display: "flex", flexDirection: "column", gap: 16 },
  yourAnswer: { padding: 14, background: "rgba(255,255,255,0.03)", borderRadius: 10 },
  aiFeedback: { padding: 14, background: "rgba(167,139,250,0.05)", borderRadius: 10 },
  btn: {
    padding: "13px 32px",
    background: "linear-gradient(135deg, #7c3aed, #2563eb)",
    color: "#fff",
    border: "none",
    borderRadius: 12,
    fontSize: 15,
    fontWeight: 700,
    cursor: "pointer",
  },
};