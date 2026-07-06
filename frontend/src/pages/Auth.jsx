import { useState } from "react";
import { api } from "../services/api";

export default function Auth({ onLogin }) {
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ email: "", password: "", full_name: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handle = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      if (mode === "login") {
        await api.login(form.email, form.password);
      } else {
        await api.register(form.email, form.full_name, form.password);
      }
      onLogin();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.bg}>
      <div style={styles.card}>
        <div style={styles.logo}>
          <span style={styles.logoIcon}>⚡</span>
          <span style={styles.logoText}>GetyourHike</span>
        </div>
        <p style={styles.tagline}>AI-Powered Interview Preparation</p>

        <div style={styles.tabs}>
          {["login", "register"].map((m) => (
            <button
              key={m}
              onClick={() => setMode(m)}
              style={{ ...styles.tab, ...(mode === m ? styles.tabActive : {}) }}
            >
              {m === "login" ? "Sign In" : "Create Account"}
            </button>
          ))}
        </div>

        <form onSubmit={submit} style={styles.form}>
          {mode === "register" && (
            <input
              style={styles.input}
              placeholder="Full Name"
              value={form.full_name}
              onChange={handle("full_name")}
              required
            />
          )}
          <input
            style={styles.input}
            type="email"
            placeholder="Email"
            value={form.email}
            onChange={handle("email")}
            required
          />
          <input
            style={styles.input}
            type="password"
            placeholder="Password"
            value={form.password}
            onChange={handle("password")}
            required
            minLength={8}
          />
          {error && <p style={styles.error}>{error}</p>}
          <button style={styles.btn} disabled={loading}>
            {loading ? "Please wait..." : mode === "login" ? "Sign In" : "Create Account"}
          </button>
        </form>

        <div style={styles.demoNote}>
          <strong>Demo:</strong> Any email + 8-char password
        </div>
      </div>
    </div>
  );
}

const styles = {
  bg: {
    minHeight: "100vh",
    background: "linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%)",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    fontFamily: "'Inter', system-ui, sans-serif",
  },
  card: {
    background: "rgba(255,255,255,0.05)",
    backdropFilter: "blur(20px)",
    border: "1px solid rgba(255,255,255,0.1)",
    borderRadius: 24,
    padding: "48px 40px",
    width: 400,
    maxWidth: "90vw",
    boxShadow: "0 25px 50px rgba(0,0,0,0.5)",
  },
  logo: { display: "flex", alignItems: "center", gap: 12, marginBottom: 8 },
  logoIcon: { fontSize: 32 },
  logoText: {
    fontSize: 28,
    fontWeight: 800,
    background: "linear-gradient(135deg, #a78bfa, #60a5fa)",
    WebkitBackgroundClip: "text",
    WebkitTextFillColor: "transparent",
  },
  tagline: { color: "rgba(255,255,255,0.5)", fontSize: 14, marginBottom: 32 },
  tabs: {
    display: "flex",
    background: "rgba(255,255,255,0.05)",
    borderRadius: 12,
    padding: 4,
    marginBottom: 28,
  },
  tab: {
    flex: 1,
    padding: "10px 0",
    border: "none",
    background: "transparent",
    color: "rgba(255,255,255,0.5)",
    cursor: "pointer",
    borderRadius: 10,
    fontSize: 14,
    fontWeight: 600,
    transition: "all 0.2s",
  },
  tabActive: {
    background: "rgba(167,139,250,0.2)",
    color: "#a78bfa",
  },
  form: { display: "flex", flexDirection: "column", gap: 14 },
  input: {
    padding: "14px 16px",
    background: "rgba(255,255,255,0.07)",
    border: "1px solid rgba(255,255,255,0.1)",
    borderRadius: 12,
    color: "#fff",
    fontSize: 15,
    outline: "none",
    transition: "border-color 0.2s",
  },
  error: {
    color: "#f87171",
    fontSize: 13,
    padding: "10px 14px",
    background: "rgba(248,113,113,0.1)",
    borderRadius: 8,
    margin: 0,
  },
  btn: {
    padding: "14px",
    background: "linear-gradient(135deg, #7c3aed, #2563eb)",
    color: "#fff",
    border: "none",
    borderRadius: 12,
    fontSize: 16,
    fontWeight: 700,
    cursor: "pointer",
    marginTop: 4,
  },
  demoNote: {
    marginTop: 20,
    padding: "10px 14px",
    background: "rgba(96,165,250,0.1)",
    borderRadius: 10,
    color: "rgba(255,255,255,0.6)",
    fontSize: 13,
    textAlign: "center",
  },
};