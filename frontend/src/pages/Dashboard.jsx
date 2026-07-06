import { useState, useEffect } from "react";
import { api, getUser } from "../services/api";

const LEVEL_COLORS = { junior: "#10b981", mid: "#f59e0b", senior: "#ef4444" };
const STATUS_COLORS = {
  pending: "#6b7280",
  active: "#3b82f6",
  completed: "#10b981",
  failed: "#ef4444",
};

export default function Dashboard({ navigate }) {
  const [sessions, setSessions] = useState([]);
  const [loading, setLoading] = useState(true);
  const user = getUser();

  useEffect(() => {
    api.getSessions()
      .then(setSessions)
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const avgScore = sessions.filter((s) => s.overall_score != null)
    .reduce((acc, s, _, arr) => acc + s.overall_score / arr.length, 0);
  const completed = sessions.filter((s) => s.status === "completed").length;

  return (
    <div style={styles.bg}>
      <nav style={styles.nav}>
        <div style={styles.navLogo}>⚡ GetYourHike</div>
        <div style={styles.navRight}>
          <span style={styles.navUser}>👤 {user?.full_name || user?.email}</span>
          <button style={styles.logoutBtn} onClick={() => api.logout()}>Logout</button>
        </div>
      </nav>

      <div style={styles.container}>
        <div style={styles.hero}>
          <h1 style={styles.heroTitle}>
            Welcome back, {user?.full_name?.split(" ")[0] || "there"} 👋
          </h1>
          <p style={styles.heroSub}>
            Practice makes perfect. Start a new mock interview to sharpen your skills.
          </p>
          <button style={styles.ctaBtn} onClick={() => navigate("setup")}>
            + New Interview Session
          </button>
        </div>

        <div style={styles.stats}>
          {[
            { label: "Sessions", value: sessions.length, icon: "🎯" },
            { label: "Completed", value: completed, icon: "✅" },
            { label: "Avg Score", value: sessions.length ? `${avgScore.toFixed(1)}/10` : "—", icon: "⭐" },
          ].map((s) => (
            <div key={s.label} style={styles.statCard}>
              <span style={styles.statIcon}>{s.icon}</span>
              <span style={styles.statValue}>{s.value}</span>
              <span style={styles.statLabel}>{s.label}</span>
            </div>
          ))}
        </div>

        <div style={styles.section}>
          <h2 style={styles.sectionTitle}>Your Sessions</h2>
          {loading ? (
            <p style={styles.empty}>Loading...</p>
          ) : sessions.length === 0 ? (
            <div style={styles.emptyCard}>
              <span style={{ fontSize: 48 }}>🎤</span>
              <p style={{ color: "rgba(255,255,255,0.5)", marginTop: 12 }}>
                No sessions yet. Start your first mock interview!
              </p>
            </div>
          ) : (
            <div style={styles.grid}>
              {sessions.map((s) => (
                <div
                  key={s.id}
                  style={styles.sessionCard}
                  onClick={() => {
                    if (s.status === "completed") navigate("report", s.id);
                    else if (s.status === "active") navigate("interview", s.id);
                  }}
                >
                  <div style={styles.sessionHeader}>
                    <span
                      style={{
                        ...styles.badge,
                        background: `${STATUS_COLORS[s.status]}22`,
                        color: STATUS_COLORS[s.status],
                      }}
                    >
                      {s.status}
                    </span>
                    {s.overall_score != null && (
                      <span style={styles.score}>{s.overall_score.toFixed(1)}/10</span>
                    )}
                  </div>
                  <h3 style={styles.sessionTitle}>{s.job_title}</h3>
                  <div style={styles.sessionMeta}>
                    <span
                      style={{
                        ...styles.levelBadge,
                        color: LEVEL_COLORS[s.experience_level],
                      }}
                    >
                      {s.experience_level}
                    </span>
                    <span style={styles.metaText}>
                      {s.total_questions} questions
                    </span>
                  </div>
                  {s.tech_stack?.length > 0 && (
                    <div style={styles.tags}>
                      {s.tech_stack.slice(0, 3).map((t) => (
                        <span key={t} style={styles.tag}>{t}</span>
                      ))}
                    </div>
                  )}
                  <p style={styles.sessionDate}>
                    {new Date(s.created_at).toLocaleDateString()}
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

const styles = {
  bg: {
    minHeight: "100vh",
    background: "#0a0a0f",
    fontFamily: "'Inter', system-ui, sans-serif",
    color: "#fff",
  },
  nav: {
    display: "flex",
    alignItems: "center",
    justifyContent: "space-between",
    padding: "0 32px",
    height: 64,
    borderBottom: "1px solid rgba(255,255,255,0.07)",
    background: "rgba(0,0,0,0.5)",
    backdropFilter: "blur(20px)",
    position: "sticky",
    top: 0,
    zIndex: 100,
  },
  navLogo: {
    fontSize: 20,
    fontWeight: 800,
    background: "linear-gradient(135deg, #a78bfa, #60a5fa)",
    WebkitBackgroundClip: "text",
    WebkitTextFillColor: "transparent",
  },
  navRight: { display: "flex", alignItems: "center", gap: 16 },
  navUser: { color: "rgba(255,255,255,0.6)", fontSize: 14 },
  logoutBtn: {
    padding: "6px 14px",
    background: "rgba(255,255,255,0.07)",
    border: "1px solid rgba(255,255,255,0.1)",
    borderRadius: 8,
    color: "rgba(255,255,255,0.6)",
    cursor: "pointer",
    fontSize: 13,
  },
  container: { maxWidth: 1100, margin: "0 auto", padding: "40px 24px" },
  hero: {
    textAlign: "center",
    padding: "48px 0 40px",
  },
  heroTitle: { fontSize: 36, fontWeight: 800, margin: "0 0 12px" },
  heroSub: { color: "rgba(255,255,255,0.5)", fontSize: 16, marginBottom: 32 },
  ctaBtn: {
    padding: "14px 32px",
    background: "linear-gradient(135deg, #7c3aed, #2563eb)",
    color: "#fff",
    border: "none",
    borderRadius: 14,
    fontSize: 16,
    fontWeight: 700,
    cursor: "pointer",
    boxShadow: "0 4px 24px rgba(124,58,237,0.4)",
  },
  stats: {
    display: "flex",
    gap: 16,
    marginBottom: 40,
    justifyContent: "center",
    flexWrap: "wrap",
  },
  statCard: {
    background: "rgba(255,255,255,0.04)",
    border: "1px solid rgba(255,255,255,0.08)",
    borderRadius: 16,
    padding: "24px 40px",
    textAlign: "center",
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    gap: 4,
  },
  statIcon: { fontSize: 28, marginBottom: 4 },
  statValue: { fontSize: 32, fontWeight: 800 },
  statLabel: { color: "rgba(255,255,255,0.4)", fontSize: 13 },
  section: {},
  sectionTitle: { fontSize: 20, fontWeight: 700, marginBottom: 20 },
  empty: { color: "rgba(255,255,255,0.4)", textAlign: "center", padding: 40 },
  emptyCard: {
    textAlign: "center",
    padding: 60,
    background: "rgba(255,255,255,0.03)",
    borderRadius: 20,
    border: "1px dashed rgba(255,255,255,0.1)",
  },
  grid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fill, minmax(300px, 1fr))",
    gap: 16,
  },
  sessionCard: {
    background: "rgba(255,255,255,0.04)",
    border: "1px solid rgba(255,255,255,0.08)",
    borderRadius: 16,
    padding: 24,
    cursor: "pointer",
    transition: "all 0.2s",
  },
  sessionHeader: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 12,
  },
  badge: {
    fontSize: 11,
    fontWeight: 700,
    padding: "4px 10px",
    borderRadius: 20,
    textTransform: "uppercase",
    letterSpacing: 0.5,
  },
  score: { fontSize: 18, fontWeight: 800, color: "#a78bfa" },
  sessionTitle: { fontSize: 16, fontWeight: 700, margin: "0 0 10px", lineHeight: 1.3 },
  sessionMeta: { display: "flex", gap: 12, marginBottom: 12, alignItems: "center" },
  levelBadge: { fontSize: 12, fontWeight: 700, textTransform: "capitalize" },
  metaText: { color: "rgba(255,255,255,0.4)", fontSize: 12 },
  tags: { display: "flex", gap: 6, flexWrap: "wrap", marginBottom: 12 },
  tag: {
    fontSize: 11,
    padding: "3px 8px",
    background: "rgba(167,139,250,0.15)",
    color: "#a78bfa",
    borderRadius: 6,
  },
  sessionDate: { color: "rgba(255,255,255,0.3)", fontSize: 12, margin: 0 },
};