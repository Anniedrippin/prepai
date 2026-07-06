import { useState, useEffect } from "react";
import { isAuthenticated } from "./services/api";
import Auth from "./pages/Auth";
import Dashboard from "./pages/Dashboard";
import InterviewSetup from "./pages/InterviewSetup";
import InterviewSession from "./pages/InterviewSession";
import Report from "./pages/Report";

export default function App() {
  const [page, setPage] = useState("dashboard");
  const [sessionId, setSessionId] = useState(null);
  const [authed, setAuthed] = useState(isAuthenticated());

  if (!authed) {
    return <Auth onLogin={() => setAuthed(true)} />;
  }

  const navigate = (p, sid = null) => {
    setPage(p);
    if (sid) setSessionId(sid);
  };

  if (page === "dashboard") return <Dashboard navigate={navigate} />;
  if (page === "setup") return <InterviewSetup navigate={navigate} />;
  if (page === "interview") return <InterviewSession sessionId={sessionId} navigate={navigate} />;
  if (page === "report") return <Report sessionId={sessionId} navigate={navigate} />;

  return <Dashboard navigate={navigate} />;
}