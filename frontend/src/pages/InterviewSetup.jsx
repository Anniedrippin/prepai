import { useState } from "react";
import { api } from "../services/api";

// const TECH_OPTIONS = [
//   "Python", "FastAPI", "Django", "React", "Node.js", "TypeScript",
//   "PostgreSQL", "Redis", "Docker", "Kubernetes", "AWS", "GraphQL",
//   "MongoDB", "Celery", "LangChain", "OpenAI API",
// ];

const ROLE_CATEGORIES = [
  {
    category: "Backend",
    icon: "⚙️",
    options: ["Python", "FastAPI", "Django", "Node.js", "Express.js", "Java", "Spring Boot", "Go", "Rust", "Ruby on Rails", "PHP", "Laravel"],
  },
  {
    category: "Frontend",
    icon: "🎨",
    options: ["React", "Next.js", "Vue.js", "Angular", "TypeScript", "JavaScript", "Tailwind CSS", "GraphQL", "Redux", "Webpack"],
  },
  {
    category: "AI / ML",
    icon: "🤖",
    options: ["LangChain", "OpenAI API", "HuggingFace", "PyTorch", "TensorFlow", "Scikit-learn", "RAG", "Vector Databases", "LangGraph", "Ollama", "Fine-tuning", "Prompt Engineering"],
  },
  {
    category: "Data",
    icon: "📊",
    options: ["SQL", "PostgreSQL", "MongoDB", "Spark", "Kafka", "Airflow", "dbt", "Snowflake", "BigQuery", "Pandas", "NumPy", "Power BI", "Tableau"],
  },
  {
    category: "DevOps / Cloud",
    icon: "☁️",
    options: ["AWS", "Azure", "GCP", "Docker", "Kubernetes", "Terraform", "CI/CD", "Jenkins", "GitHub Actions", "Ansible", "Linux", "Prometheus", "Grafana"],
  },
  {
    category: "Infrastructure",
    icon: "🔧",
    options: ["Redis", "Celery", "RabbitMQ", "Nginx", "Elasticsearch", "gRPC", "REST APIs", "Microservices", "WebSockets", "SAP", "Salesforce", "ServiceNow"],
  },
  {
    category: "Management",
    icon: "📋",
    options: ["Agile", "Scrum", "Kanban", "JIRA", "Product Roadmap", "OKRs", "Stakeholder Management", "Risk Management", "Budget Planning", "Team Leadership"],
  },
  {
    category: "HR",
    icon: "👥",
    options: ["Talent Acquisition", "Performance Management", "HRMS", "Onboarding", "Employee Engagement", "Compensation & Benefits", "Labor Law", "Diversity & Inclusion", "Succession Planning"],
  },
  {
    category: "Marketing",
    icon: "📣",
    options: ["SEO", "SEM", "Google Ads", "Meta Ads", "Content Marketing", "Email Marketing", "HubSpot", "Salesforce CRM", "Brand Strategy", "Market Research", "Analytics"],
  },
  {
    category: "Social Media",
    icon: "📱",
    options: ["Instagram", "LinkedIn", "Twitter/X", "TikTok", "YouTube", "Content Creation", "Community Management", "Influencer Marketing", "Social Analytics", "Hootsuite"],
  },
  {
    category: "Finance",
    icon: "💰",
    options: ["Financial Modeling", "Excel", "SAP FI", "QuickBooks", "Budgeting", "Forecasting", "Risk Analysis", "Auditing", "Tax Compliance", "ERP Systems"],
  },
  {
    category: "Sales",
    icon: "🤝",
    options: ["B2B Sales", "CRM", "Salesforce", "Cold Outreach", "Pipeline Management", "Negotiation", "Account Management", "Sales Analytics", "Lead Generation"],
  },
];

export default function InterviewSetup({ navigate }) {
  const [form, setForm] = useState({
    job_title: "",
    job_description: "",
    tech_stack: [],
    experience_level: "mid",
    total_questions: 5,
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const toggleTech = (t) => {
    setForm((f) => ({
      ...f,
      tech_stack: f.tech_stack.includes(t)
        ? f.tech_stack.filter((x) => x !== t)
        : [...f.tech_stack, t],
    }));
  };

  const submit = async () => {
    if (!form.job_title || !form.job_description) {
      setError("Please fill in job title and description.");
      return;
    }
    if (form.job_description.length < 50) {
      setError("Job description must be at least 50 characters.");
      return;
    }
    setError("");
    setLoading(true);
    try {
      const res = await api.createSession(form);
      navigate("interview", res.session_id);
    } catch (err) {
      setError(err.message);
      setLoading(false);
    }
  };

  return (
    <div style={styles.bg}>
      <div style={styles.container}>
        <button style={styles.back} onClick={() => navigate("dashboard")}>
          ← Back
        </button>

        <div style={styles.header}>
          <h1 style={styles.title}>Set Up Your Interview</h1>
          <p style={styles.subtitle}>
            Paste a real job description for the most relevant questions
          </p>
        </div>

        <div style={styles.card}>
          <div style={styles.field}>
            <label style={styles.label}>Job Title *</label>
            <input
              style={styles.input}
              placeholder="e.g. Senior Python Backend Engineer"
              value={form.job_title}
              onChange={(e) => setForm({ ...form, job_title: e.target.value })}
            />
          </div>

          <div style={styles.field}>
            <label style={styles.label}>Job Description *</label>
            <textarea
              style={{ ...styles.input, ...styles.textarea }}
              placeholder="Paste the job description here (min 50 characters)..."
              value={form.job_description}
              onChange={(e) => setForm({ ...form, job_description: e.target.value })}
            />
            <span style={styles.hint}>{form.job_description.length} chars</span>
          </div>

          {/* <div style={styles.field}>
            <label style={styles.label}>Tech Stack (select all relevant)</label>
            <div style={styles.techGrid}>
              {TECH_OPTIONS.map((t) => (
                <button
                  key={t}
                  onClick={() => toggleTech(t)}
                  style={{
                    ...styles.techBtn,
                    ...(form.tech_stack.includes(t) ? styles.techBtnActive : {}),
                  }}
                >
                  {t}
                </button>
              ))}
            </div>
          </div> */}

          <div style={styles.field}>
            <label style={styles.label}>
              Skills & Tools 
              <span style={styles.selectedCount}>
                {form.tech_stack.length} selected
              </span>
            </label>

            {ROLE_CATEGORIES.map((cat) => (
              <div key={cat.category} style={styles.categoryBlock}>
                <div style={styles.categoryHeader}>
                  <span>{cat.icon}</span>
                  <span style={styles.categoryName}>{cat.category}</span>
                </div>
                <div style={styles.techGrid}>
                  {cat.options.map((t) => (
                    <button
                      key={t}
                      onClick={() => toggleTech(t)}
                      style={{
                        ...styles.techBtn,
                        ...(form.tech_stack.includes(t) ? styles.techBtnActive : {}),
                      }}
                    >
                      {t}
                    </button>
                  ))}
                </div>
              </div>
            ))}
          </div>

          <div style={styles.row}>
            <div style={styles.field}>
              <label style={styles.label}>Experience Level</label>
              <div style={styles.levelBtns}>
                {[
                  { value: "junior", label: "Junior", sub: "0–2 yrs" },
                  { value: "mid", label: "Mid", sub: "2–5 yrs" },
                  { value: "senior", label: "Senior", sub: "5+ yrs" },
                ].map((l) => (
                  <button
                    key={l.value}
                    onClick={() => setForm({ ...form, experience_level: l.value })}
                    style={{
                      ...styles.levelBtn,
                      ...(form.experience_level === l.value ? styles.levelBtnActive : {}),
                    }}
                  >
                    <span style={{ fontWeight: 700 }}>{l.label}</span>
                    <span style={{ fontSize: 11, opacity: 0.7 }}>{l.sub}</span>
                  </button>
                ))}
              </div>
            </div>

            <div style={styles.field}>
              <label style={styles.label}>
                Number of Questions: <strong>{form.total_questions}</strong>
              </label>
              <input
                type="range"
                min={3}
                max={15}
                value={form.total_questions}
                onChange={(e) =>
                  setForm({ ...form, total_questions: parseInt(e.target.value) })
                }
                style={styles.slider}
              />
              <div style={styles.sliderLabels}>
                <span>3</span>
                <span>15</span>
              </div>
            </div>
          </div>

          {error && <p style={styles.error}>{error}</p>}

          <div style={styles.ragNote}>
            <span style={{ fontSize: 16 }}>🧠</span>
            <p style={{ margin: 0, fontSize: 13 }}>
              <strong>RAG-Powered:</strong> Our AI retrieves relevant technical knowledge
              from the knowledge base before generating your questions.
            </p>
          </div>

          <button
            style={{ ...styles.submitBtn, ...(loading ? styles.submitDisabled : {}) }}
            onClick={submit}
            disabled={loading}
          >
            {loading ? "Creating your interview..." : "Start Interview →"}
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
  container: { maxWidth: 720, margin: "0 auto" },
  back: {
    background: "none",
    border: "none",
    color: "rgba(255,255,255,0.5)",
    cursor: "pointer",
    fontSize: 14,
    padding: 0,
    marginBottom: 24,
  },
  header: { marginBottom: 32 },
  title: { fontSize: 32, fontWeight: 800, margin: "0 0 8px" },
  subtitle: { color: "rgba(255,255,255,0.5)", margin: 0 },
  card: {
    background: "rgba(255,255,255,0.04)",
    border: "1px solid rgba(255,255,255,0.08)",
    borderRadius: 20,
    padding: 32,
    display: "flex",
    flexDirection: "column",
    gap: 24,
  },
  field: { display: "flex", flexDirection: "column", gap: 8 },
  label: { fontSize: 14, fontWeight: 600, color: "rgba(255,255,255,0.8)" },
  input: {
    padding: "12px 16px",
    background: "rgba(255,255,255,0.06)",
    border: "1px solid rgba(255,255,255,0.1)",
    borderRadius: 12,
    color: "#fff",
    fontSize: 15,
    outline: "none",
    resize: "none",
    fontFamily: "inherit",
  },
  textarea: { minHeight: 120, lineHeight: 1.6 },
  hint: { fontSize: 11, color: "rgba(255,255,255,0.3)", alignSelf: "flex-end" },
  techGrid: { display: "flex", flexWrap: "wrap", gap: 8 },
  techBtn: {
    padding: "6px 14px",
    background: "rgba(255,255,255,0.05)",
    border: "1px solid rgba(255,255,255,0.1)",
    borderRadius: 20,
    color: "rgba(255,255,255,0.6)",
    cursor: "pointer",
    fontSize: 13,
    transition: "all 0.15s",
  },
  techBtnActive: {
    background: "rgba(167,139,250,0.2)",
    border: "1px solid #a78bfa",
    color: "#a78bfa",
  },
  row: { display: "grid", gridTemplateColumns: "1fr 1fr", gap: 24 },
  levelBtns: { display: "flex", gap: 8 },
  levelBtn: {
    flex: 1,
    padding: "12px 8px",
    background: "rgba(255,255,255,0.05)",
    border: "1px solid rgba(255,255,255,0.1)",
    borderRadius: 12,
    color: "rgba(255,255,255,0.6)",
    cursor: "pointer",
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    gap: 2,
    fontSize: 13,
  },
  levelBtnActive: {
    background: "rgba(167,139,250,0.2)",
    border: "1px solid #a78bfa",
    color: "#a78bfa",
  },
  slider: { width: "100%", accentColor: "#7c3aed" },
  sliderLabels: {
    display: "flex",
    justifyContent: "space-between",
    fontSize: 11,
    color: "rgba(255,255,255,0.3)",
  },
  ragNote: {
    display: "flex",
    gap: 12,
    padding: "14px 16px",
    background: "rgba(167,139,250,0.08)",
    border: "1px solid rgba(167,139,250,0.2)",
    borderRadius: 12,
    color: "rgba(255,255,255,0.7)",
    alignItems: "flex-start",
  },
  error: {
    color: "#f87171",
    background: "rgba(248,113,113,0.1)",
    padding: "10px 14px",
    borderRadius: 10,
    fontSize: 14,
    margin: 0,
  },
  submitBtn: {
    padding: "16px",
    background: "linear-gradient(135deg, #7c3aed, #2563eb)",
    color: "#fff",
    border: "none",
    borderRadius: 14,
    fontSize: 16,
    fontWeight: 700,
    cursor: "pointer",
    boxShadow: "0 4px 24px rgba(124,58,237,0.3)",
  },
  submitDisabled: { opacity: 0.6, cursor: "not-allowed" },

  selectedCount: {
  marginLeft: 10,
  fontSize: 12,
  padding: "2px 8px",
  background: "rgba(167,139,250,0.2)",
  color: "#a78bfa",
  borderRadius: 10,
  fontWeight: 600,
},
categoryBlock: {
  marginBottom: 20,
},
categoryHeader: {
  display: "flex",
  alignItems: "center",
  gap: 8,
  marginBottom: 10,
},
categoryName: {
  fontSize: 13,
  fontWeight: 700,
  color: "rgba(255,255,255,0.6)",
  textTransform: "uppercase",
  letterSpacing: "0.05em",
  },

};