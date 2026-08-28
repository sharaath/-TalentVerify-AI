import React from "react";
import { SessionProvider, useSession } from "./state/SessionContext";
import Upload from "./pages/Upload";
import RoleSelect from "./pages/RoleSelect";
import Interview from "./pages/Interview";
import Summary from "./pages/Summary";

function MainAppContent() {
  const { stage, error, setError } = useSession();

  const renderStage = () => {
    switch (stage) {
      case "upload":
        return <Upload />;
      case "role_select":
        return <RoleSelect />;
      case "interview":
        return <Interview />;
      case "summary":
        return <Summary />;
      default:
        return <Upload />;
    }
  };

  return (
    <div className="app-container">
      {/* Top Header */}
      <header className="header">
        <div className="logo">
          AI Candidate Screen <div className="logo-dot"></div>
        </div>
        
        {/* Step Indicator Progress Bar */}
        <div className="stage-indicator">
          <div className={`stage-step ${stage === "upload" ? "active" : stage !== "upload" ? "completed" : ""}`}>
            <span>1</span> Upload Resume
          </div>
          <div className="stage-separator">➔</div>
          <div className={`stage-step ${stage === "role_select" ? "active" : ["interview", "summary"].includes(stage) ? "completed" : ""}`}>
            <span>2</span> Choose Role
          </div>
          <div className="stage-separator">➔</div>
          <div className={`stage-step ${stage === "interview" ? "active" : stage === "summary" ? "completed" : ""}`}>
            <span>3</span> Technical Q&A
          </div>
          <div className="stage-separator">➔</div>
          <div className={`stage-step ${stage === "summary" ? "active" : ""}`}>
            <span>4</span> Scorecard
          </div>
        </div>
      </header>

      {/* Global Error Banner */}
      {error && (
        <div className="error-card">
          <span>⚠️ {error}</span>
          <span className="error-close" onClick={() => setError(null)}>✕</span>
        </div>
      )}

      {/* Active Page View */}
      <main style={{ flex: 1 }}>
        {renderStage()}
      </main>

      <footer style={{ marginTop: "3rem", padding: "1.5rem 0", textAlign: "center", borderTop: "1px solid rgba(255,255,255,0.03)", color: "#475569", fontSize: "0.8rem", fontWeight: 500 }}>
        Powered by AI Engine & Claude-3.5-Sonnet RAG Pipeline
      </footer>
    </div>
  );
}

export default function App() {
  return (
    <SessionProvider>
      <MainAppContent />
    </SessionProvider>
  );
}
