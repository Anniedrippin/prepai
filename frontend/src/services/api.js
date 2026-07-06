const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";

class ApiService {
  constructor() {
    this.token = localStorage.getItem("token");
  }

  setToken(token) {
    this.token = token;
    localStorage.setItem("token", token);
  }

  clearToken() {
    this.token = null;
    localStorage.removeItem("token");
    localStorage.removeItem("user");
  }

  async request(endpoint, options = {}) {
    const headers = {
      "Content-Type": "application/json",
      ...(this.token && { Authorization: `Bearer ${this.token}` }),
      ...options.headers,
    };

    const res = await fetch(`${BASE_URL}${endpoint}`, {
      ...options,
      headers,
    });

    if (res.status === 401) {
      this.clearToken();
      window.location.href = "/login";
      return;
    }

    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || "Request failed");
    }
    return data;
  }

  // ── Auth ──────────────────────────────────────────────────────────────────
  async register(email, fullName, password) {
    const data = await this.request("/auth/register", {
      method: "POST",
      body: JSON.stringify({ email, full_name: fullName, password }),
    });
    this.setToken(data.access_token);
    localStorage.setItem("user", JSON.stringify(data.user));
    return data;
  }

  async login(email, password) {
    const data = await this.request("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    this.setToken(data.access_token);
    localStorage.setItem("user", JSON.stringify(data.user));
    return data;
  }

  logout() {
    this.clearToken();
    window.location.href = "/login";
  }

  // ── Sessions ──────────────────────────────────────────────────────────────
  async createSession(payload) {
    return this.request("/sessions", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  async getSessions() {
    return this.request("/sessions");
  }

  async getSessionStatus(sessionId) {
    return this.request(`/sessions/${sessionId}/status`);
  }

  async getQuestions(sessionId) {
    return this.request(`/sessions/${sessionId}/questions`);
  }

  async submitAnswer(sessionId, questionId, userAnswer) {
    return this.request(
      `/sessions/${sessionId}/questions/${questionId}/answer`,
      {
        method: "POST",
        body: JSON.stringify({ user_answer: userAnswer }),
      },
    );
  }

  async getFeedback(sessionId, questionId) {
    return this.request(
      `/sessions/${sessionId}/questions/${questionId}/feedback`,
    );
  }

  async getReport(sessionId) {
    return this.request(`/sessions/${sessionId}/report`);
  }

  // ── RAG ───────────────────────────────────────────────────────────────────
  async seedKnowledgeBase() {
    return this.request("/rag/seed", { method: "POST" });
  }

  async getRagStats() {
    return this.request("/rag/stats");
  }
}

export const api = new ApiService();

export function getUser() {
  try {
    return JSON.parse(localStorage.getItem("user"));
  } catch {
    return null;
  }
}

export function isAuthenticated() {
  return !!localStorage.getItem("token");
}
