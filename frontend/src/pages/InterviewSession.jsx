import { useState, useEffect, useRef } from "react";
import { api } from "../services/api";

const CATEGORY_ICONS = {
  technical: "⚙️",
  behavioral: "🧠",
  system_design: "🏗️",
  coding: "💻",
};

const DIFF_COLORS = { easy: "#10b981", medium: "#f59e0b", hard: "#ef4444" };

export default function InterviewSession({ sessionId, navigate }) {
  const [status, setStatus] = useState("pending");
  const [questions, setQuestions] = useState([]);
  const [currentIdx, setCurrentIdx] = useState(0);
  const [answer, setAnswer] = useState("");
  const [feedback, setFeedback] = useState(null);
  const [feedbackLoading, setFeedbackLoading] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [pollCount, setPollCount] = useState(0);
  const pollRef = useRef(null);

  // Poll for questions to be ready
  useEffect(() => {
    if (status !== "active") {
      pollRef.current = setInterval(async () => {
        try {
          const s = await api.getSessionStatus(sessionId);
          setPollCount((c) => c + 1);
          if (s.status === "active" || s.questions_ready > 0) {
            clearInterval(pollRef.current);
            const qs = await api.getQuestions(sessionId);
            setQuestions(qs);
            setStatus("active");
          } else if (s.status === "failed") {
            clearInterval(pollRef.current);
            setStatus("failed");
          }
        } catch (err) {
          console.error(err);
        }
      }, 2000);
    }
    return () => clearInterval(pollRef.current);
  }, [sessionId, status]);

  const submitAnswer = async () => {
    if (!answer.trim() || answer.length < 10) return;
    setFeedbackLoading(true);
    setSubmitted(true);

    const q = questions[currentIdx];
    try {
      await api.submitAnswer(sessionId, q.id, answer);

      // Poll for feedback
      let attempts = 0;
      const feedbackPoll = setInterval(async () => {
        attempts++;
        try {
          const fb = await api.getFeedback(sessionId, q.id);
          clearInterval(feedbackPoll);
          setFeedback(fb);
          setFeedbackLoading(false);
        } catch {
          if (attempts > 30) {
            clearInterval(feedbackPoll);
            setFeedbackLoading(false);
          }
        }
      }, 2000);
    } catch (err) {
      setFeedbackLoading(false);
    }
  };

  const nextQuestion = () => {
    if (currentIdx + 1 >= questions.length) {
      navigate("report", sessionId);
    } else {
      setCurrentIdx((i) => i + 1);
      setAnswer("");
      setFeedback(null);
      setSubmitted(false);
      setFeedbackLoading(false);
    }
  };

  // Loading state
  if (status === "pending") {
    return (
      <div style={{ ...styles.bg, ...styles.center }}>
        <div style={styles.loadingCard}>
          <div style={styles.spinner} />
          <h2 style={{ margin: "24px 0 8px", fontSize: 22 }}>Generating Your Questions</h2>
          <p style={{ color: "rgba(255,255,255,0.5)", margin: 0 }}>
            Our AI is retrieving relevant knowledge and crafting personalized questions...
          </p>
          <div style={styles.ragSteps}>
            {[
              { label: "Analyzing job description", done: pollCount > 1 },
              { label: "RAG: Retrieving knowledge context", done: pollCount > 3 },
              { label: "LLM: Generating tailored questions", done: pollCount > 5 },
              { label: "Finalizing your interview", done: status === "active" },
            ].map((step) => (
              <div key={step.label} style={styles.ragStep}>
                <span style={{ color: step.done ? "#10b981" : "rgba(255,255,255,0.3)" }}>
                  {step.done ? "✓" : "○"}
                </span>
                <span
                  style={{
                    color: step.done ? "#fff" : "rgba(255,255,255,0.4)",
                    fontSize: 14,
                  }}
                >
                  {step.label}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  if (status === "failed") {
    return (
      <div style={{ ...styles.bg, ...styles.center }}>
        <div style={styles.loadingCard}>
          <span style={{ fontSize: 48 }}>❌</span>
          <h2>Generation Failed</h2>
          <p style={{ color: "rgba(255,255,255,0.5)" }}>
            Something went wrong. Please check your API key configuration.
          </p>
          <button style={styles.btn} onClick={() => navigate("dashboard")}>
            Back to Dashboard
          </button>
        </div>
      </div>
    );
  }

  // const q = questions[currentIdx];
  // const progress = ((currentIdx + (submitted ? 1 : 0)) / questions.length) * 100;
     const q = questions[currentIdx];
      // Guard: don't render if questions aren't loaded yet
      if (status === "active" && (!q || questions.length === 0)) {
        return (
          <div style={{ ...styles.bg, display: "flex", alignItems: "center", justifyContent: "center" }}>
            <p style={{ color: "rgba(255,255,255,0.5)" }}>Loading questions...</p>
          </div>
        );
      }
      const progress = ((currentIdx + (submitted ? 1 : 0)) / questions.length) * 100; 
  return (
    <div style={styles.bg}>
      {/* Progress bar */}
      <div style={styles.progressBar}>
        <div style={{ ...styles.progressFill, width: `${progress}%` }} />
      </div>

      <div style={styles.container}>
        {/* Header */}
        <div style={styles.header}>
          <button style={styles.back} onClick={() => navigate("dashboard")}>← Exit</button>
          <div style={styles.questionCounter}>
            Question {currentIdx + 1} of {questions.length}
          </div>
        </div>

        {/* Question Card */}
        <div style={styles.questionCard}>
          <div style={styles.questionMeta}>
            <span style={styles.categoryBadge}>
              {CATEGORY_ICONS[q.category]} {q.category.replace("_", " ")}
            </span>
            <span
              style={{
                ...styles.diffBadge,
                color: DIFF_COLORS[q.difficulty],
                background: `${DIFF_COLORS[q.difficulty]}22`,
              }}
            >
              {q.difficulty}
            </span>
          </div>
          <h2 style={styles.questionText}>{q.question_text}</h2>
        </div>

        {/* Answer Area */}
        {!submitted ? (
          <div style={styles.answerArea}>
            <label style={styles.label}>Your Answer</label>
            <textarea
              style={styles.textarea}
              placeholder="Type your answer here. Be specific and use examples where relevant..."
              value={answer}
              onChange={(e) => setAnswer(e.target.value)}
              rows={8}
            />
            <div style={styles.answerFooter}>
              <span style={{ color: "rgba(255,255,255,0.3)", fontSize: 13 }}>
                {answer.length} chars (min 10)
              </span>
              <button
                style={{
                  ...styles.btn,
                  ...(answer.length < 10 ? styles.btnDisabled : {}),
                }}
                onClick={submitAnswer}
                disabled={answer.length < 10}
              >
                Submit Answer →
              </button>
            </div>
          </div>
        ) : feedbackLoading ? (
          <div style={styles.feedbackLoading}>
            <div style={styles.spinner} />
            <p style={{ color: "rgba(255,255,255,0.5)" }}>
              AI is evaluating your answer with RAG context...
            </p>
          </div>
        ) : feedback ? (
          <div style={styles.feedbackCard}>
            <div style={styles.scoreRow}>
              <div style={styles.scoreCircle}>
                <span style={styles.scoreNum}>{feedback.score?.toFixed(1)}</span>
                <span style={styles.scoreDen}>/10</span>
              </div>
              <div>
                <h3 style={{ margin: "0 0 4px", fontSize: 18 }}>AI Feedback</h3>
                <span style={{ color: "rgba(255,255,255,0.4)", fontSize: 13 }}>
                  Processed in {feedback.processing_time_ms}ms
                </span>
              </div>
            </div>

            <p style={styles.feedbackText}>{feedback.ai_feedback}</p>

            <div style={styles.feedbackCols}>
              <div style={styles.feedbackSection}>
                <h4 style={{ ...styles.sectionTitle, color: "#10b981" }}>✓ Strengths</h4>
                {(feedback.strengths || []).map((s, i) => (
                  <div key={i} style={styles.listItem}>• {s}</div>
                ))}
              </div>
              <div style={styles.feedbackSection}>
                <h4 style={{ ...styles.sectionTitle, color: "#f59e0b" }}>↗ Improvements</h4>
                {(feedback.improvements || []).map((s, i) => (
                  <div key={i} style={styles.listItem}>• {s}</div>
                ))}
              </div>
            </div>

            <div style={styles.sampleAnswer}>
              <h4 style={styles.sectionTitle}>💡 Sample Answer</h4>
              <p style={{ color: "rgba(255,255,255,0.7)", lineHeight: 1.6, margin: 0 }}>
                {feedback.sample_answer || "Sample answer not available"}
              </p>
            </div>

            <button style={styles.btn} onClick={nextQuestion}>
              {currentIdx + 1 >= questions.length ? "View Full Report →" : "Next Question →"}
            </button>
          </div>
        ) : null}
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
  },
  center: { display: "flex", alignItems: "center", justifyContent: "center" },
  progressBar: {
    height: 3,
    background: "rgba(255,255,255,0.07)",
    position: "sticky",
    top: 0,
    zIndex: 100,
  },
  progressFill: {
    height: "100%",
    background: "linear-gradient(90deg, #7c3aed, #2563eb)",
    transition: "width 0.5s ease",
  },
  container: { maxWidth: 760, margin: "0 auto", padding: "32px 24px" },
  header: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 28,
  },
  back: {
    background: "none",
    border: "none",
    color: "rgba(255,255,255,0.5)",
    cursor: "pointer",
    fontSize: 14,
  },
  questionCounter: {
    color: "rgba(255,255,255,0.5)",
    fontSize: 14,
    padding: "6px 14px",
    background: "rgba(255,255,255,0.05)",
    borderRadius: 20,
  },
  questionCard: {
    background: "rgba(255,255,255,0.04)",
    border: "1px solid rgba(255,255,255,0.08)",
    borderRadius: 20,
    padding: 28,
    marginBottom: 24,
  },
  questionMeta: { display: "flex", gap: 10, marginBottom: 16 },
  categoryBadge: {
    fontSize: 12,
    padding: "4px 12px",
    background: "rgba(167,139,250,0.15)",
    color: "#a78bfa",
    borderRadius: 20,
    textTransform: "capitalize",
    fontWeight: 600,
  },
  diffBadge: {
    fontSize: 12,
    padding: "4px 12px",
    borderRadius: 20,
    fontWeight: 600,
    textTransform: "capitalize",
  },
  questionText: { fontSize: 20, fontWeight: 600, lineHeight: 1.5, margin: 0 },
  answerArea: { display: "flex", flexDirection: "column", gap: 12 },
  label: { fontSize: 14, fontWeight: 600, color: "rgba(255,255,255,0.7)" },
  textarea: {
    padding: "16px",
    background: "rgba(255,255,255,0.05)",
    border: "1px solid rgba(255,255,255,0.1)",
    borderRadius: 14,
    color: "#fff",
    fontSize: 15,
    lineHeight: 1.7,
    resize: "vertical",
    outline: "none",
    fontFamily: "inherit",
  },
  answerFooter: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
  },
  btn: {
    padding: "13px 28px",
    background: "linear-gradient(135deg, #7c3aed, #2563eb)",
    color: "#fff",
    border: "none",
    borderRadius: 12,
    fontSize: 15,
    fontWeight: 700,
    cursor: "pointer",
  },
  btnDisabled: { opacity: 0.4, cursor: "not-allowed" },
  feedbackLoading: {
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    padding: 60,
    gap: 16,
  },
  feedbackCard: {
    background: "rgba(255,255,255,0.04)",
    border: "1px solid rgba(255,255,255,0.08)",
    borderRadius: 20,
    padding: 28,
    display: "flex",
    flexDirection: "column",
    gap: 24,
  },
  scoreRow: { display: "flex", alignItems: "center", gap: 20 },
  scoreCircle: {
    width: 72,
    height: 72,
    borderRadius: "50%",
    background: "linear-gradient(135deg, #7c3aed, #2563eb)",
    display: "flex",
    alignItems: "baseline",
    justifyContent: "center",
    gap: 2,
    flexShrink: 0,
  },
  scoreNum: { fontSize: 24, fontWeight: 800 },
  scoreDen: { fontSize: 13, opacity: 0.7 },
  feedbackText: {
    color: "rgba(255,255,255,0.8)",
    lineHeight: 1.7,
    margin: 0,
    fontSize: 15,
  },
  feedbackCols: { display: "grid", gridTemplateColumns: "1fr 1fr", gap: 20 },
  feedbackSection: {
    background: "rgba(255,255,255,0.03)",
    borderRadius: 14,
    padding: 16,
  },
  sectionTitle: { fontSize: 13, fontWeight: 700, textTransform: "uppercase", marginBottom: 12 },
  listItem: {
    color: "rgba(255,255,255,0.7)",
    fontSize: 14,
    lineHeight: 1.6,
    marginBottom: 6,
  },
  sampleAnswer: {
    background: "rgba(167,139,250,0.08)",
    border: "1px solid rgba(167,139,250,0.2)",
    borderRadius: 14,
    padding: 20,
  },
  loadingCard: {
    background: "rgba(255,255,255,0.04)",
    border: "1px solid rgba(255,255,255,0.08)",
    borderRadius: 24,
    padding: 48,
    maxWidth: 480,
    width: "90%",
    textAlign: "center",
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
  },
  spinner: {
    width: 48,
    height: 48,
    border: "3px solid rgba(255,255,255,0.1)",
    borderTop: "3px solid #a78bfa",
    borderRadius: "50%",
    animation: "spin 1s linear infinite",
  },
  ragSteps: {
    display: "flex",
    flexDirection: "column",
    gap: 12,
    marginTop: 28,
    alignSelf: "stretch",
    textAlign: "left",
  },
  ragStep: { display: "flex", gap: 12, alignItems: "center" },
};