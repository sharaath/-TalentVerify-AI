import React, { useState } from "react";
import { useSession } from "../state/SessionContext";

export default function Summary() {
  const { summaryData, resetSession } = useSession();
  const [expandedIndex, setExpandedIndex] = useState(0);

  if (!summaryData) return null;

  const toggleAccordion = (index) => {
    setExpandedIndex(expandedIndex === index ? -1 : index);
  };

  const handleExportJSON = () => {
    const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(summaryData, null, 2));
    const downloadAnchor = document.createElement("a");
    downloadAnchor.setAttribute("href", dataStr);
    downloadAnchor.setAttribute("download", `evaluation_summary_${summaryData.session_id.substring(0, 8)}.json`);
    document.body.appendChild(downloadAnchor);
    downloadAnchor.click();
    downloadAnchor.remove();
  };

  return (
    <div className="glass-card">
      <h1>Interview Scorecard</h1>
      <p className="subtitle">
        Your screening interview is complete. Below is the structured analysis of your technical responses.
      </p>

      {/* Grid: Scorecard & Core Metrics */}
      <div className="summary-grid">
        {/* Scorecard Radial */}
        <div className="stats-card glass-card" style={{ padding: "2rem 1.5rem" }}>
          <div className="score-badge">
            <span className="score-num">{summaryData.overall_score}</span>
            <span className="score-lbl">Avg Score</span>
          </div>
          <div>
            <h3 style={{ margin: "0.5rem 0 0.2rem 0", fontFamily: "Outfit" }}>{summaryData.target_role}</h3>
            <span style={{ fontSize: "0.75rem", color: "#64748b", textTransform: "uppercase", fontWeight: 700 }}>
              Assessment Track
            </span>
          </div>
        </div>

        {/* Evaluation Statement */}
        <div className="glass-card" style={{ padding: "2rem", display: "flex", flexDirection: "column", justifyContent: "center" }}>
          <h3 style={{ fontFamily: "Outfit", margin: "0 0 0.75rem 0", color: "#818cf8" }}>Evaluation Insights</h3>
          <p style={{ margin: 0, fontSize: "0.95rem", lineHeight: "1.6", color: "#cbd5e1" }}>
            {summaryData.overall_insight}
          </p>
          
          <div style={{ marginTop: "1.25rem" }}>
            <span style={{ fontSize: "0.8rem", color: "#64748b", fontWeight: 700, textTransform: "uppercase", marginRight: "0.5rem" }}>
              Extracted Resume Skills:
            </span>
            <div className="tag-list" style={{ display: "inline-flex", flexWrap: "wrap", gap: "0.4rem", marginTop: "0.5rem" }}>
              {summaryData.candidate_technologies.slice(0, 4).map((tech) => (
                <span key={tech} className="tag tag-tech" style={{ fontSize: "0.7rem", padding: "0.15rem 0.5rem" }}>{tech}</span>
              ))}
              {summaryData.candidate_skills.slice(0, 4).map((skill) => (
                <span key={skill} className="tag" style={{ fontSize: "0.7rem", padding: "0.15rem 0.5rem" }}>{skill}</span>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Topic Coverage Indicators */}
      <div style={{ marginBottom: "2.5rem" }}>
        <h3 style={{ fontFamily: "Outfit", fontSize: "1.2rem", marginBottom: "1rem" }}>Topic Deep-Dive Ratings</h3>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "1rem" }}>
          {summaryData.topic_coverage.map((tc) => (
            <div
              key={tc.topic}
              className="glass-card"
              style={{
                padding: "1rem 1.5rem",
                display: "flex",
                alignItems: "center",
                gap: "1.5rem",
                flex: "1 1 200px",
              }}
            >
              <div>
                <div style={{ fontWeight: 700, fontSize: "0.95rem" }}>{tc.topic}</div>
                <div style={{ fontSize: "0.75rem", color: "#64748b", marginTop: "0.2rem" }}>
                  Average: {tc.average_score}/10
                </div>
              </div>
              <span
                className="tag"
                style={{
                  marginLeft: "auto",
                  background:
                    tc.rating === "Strong"
                      ? "rgba(52, 211, 153, 0.1)"
                      : tc.rating === "Needs Practice"
                      ? "rgba(251, 191, 36, 0.1)"
                      : "rgba(239, 68, 68, 0.1)",
                  color:
                    tc.rating === "Strong"
                      ? "#34d399"
                      : tc.rating === "Needs Practice"
                      ? "#fbbf24"
                      : "#fca5a5",
                  border:
                    tc.rating === "Strong"
                      ? "1px solid rgba(52, 211, 153, 0.2)"
                      : tc.rating === "Needs Practice"
                      ? "1px solid rgba(251, 191, 36, 0.2)"
                      : "1px solid rgba(239, 68, 68, 0.2)",
                }}
              >
                {tc.rating}
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Accordion List for Q&A trace */}
      <div style={{ marginBottom: "2.5rem" }}>
        <h3 style={{ fontFamily: "Outfit", fontSize: "1.2rem", marginBottom: "1rem" }}>Interview Transcript & Feedback</h3>
        {summaryData.qa_pairs.map((qa, index) => (
          <div key={qa.question.id} className="accordion-item">
            <div className="accordion-header" onClick={() => toggleAccordion(index)}>
              <span style={{ display: "flex", alignItems: "center", gap: "0.75rem" }}>
                <span
                  style={{
                    display: "inline-flex",
                    alignItems: "center",
                    justifyContent: "center",
                    width: "24px",
                    height: "24px",
                    borderRadius: "50%",
                    background: "rgba(99, 102, 241, 0.1)",
                    color: "#818cf8",
                    fontSize: "0.8rem",
                    fontWeight: 700,
                  }}
                >
                  {index + 1}
                </span>
                <span style={{ fontSize: "0.95rem" }}>{qa.question.topic || "Technical Concept"}</span>
              </span>

              <span style={{ display: "flex", alignItems: "center", gap: "1rem" }}>
                {qa.answer ? (
                  <span
                    className="tag"
                    style={{
                      fontSize: "0.75rem",
                      background: "rgba(129, 140, 248, 0.1)",
                      color: "#c7d2fe",
                      borderColor: "rgba(129, 140, 248, 0.2)",
                    }}
                  >
                    Score: {qa.answer.evaluation.score}/10
                  </span>
                ) : (
                  <span className="tag" style={{ background: "rgba(239,68,68,0.1)", color: "#fca5a5", borderColor: "rgba(239,68,68,0.2)" }}>
                    Unanswered
                  </span>
                )}
                <span>{expandedIndex === index ? "▼" : "▶"}</span>
              </span>
            </div>

            {expandedIndex === index && (
              <div className="accordion-body">
                {/* Question Details */}
                <div style={{ marginBottom: "1.25rem" }}>
                  <div style={{ fontSize: "0.75rem", color: "#64748b", fontWeight: 700, textTransform: "uppercase", marginBottom: "0.25rem" }}>
                    Question
                  </div>
                  <div style={{ fontSize: "1rem", color: "#f1f5f9", fontWeight: 500 }}>
                    {qa.question.question_text}
                  </div>
                </div>

                {/* Answer Details */}
                <div style={{ marginBottom: "1.25rem", paddingLeft: "1rem", borderLeft: "3px solid rgba(255,255,255,0.08)" }}>
                  <div style={{ fontSize: "0.75rem", color: "#64748b", fontWeight: 700, textTransform: "uppercase", marginBottom: "0.25rem" }}>
                    Your Answer
                  </div>
                  <div style={{ fontSize: "0.95rem", color: "#cbd5e1", fontStyle: "italic", whiteSpace: "pre-wrap" }}>
                    {qa.answer ? qa.answer.answer_text : "No answer was provided."}
                  </div>
                </div>

                {/* Evaluation Feedback */}
                {qa.answer && (
                  <div className="grid-2" style={{ marginTop: "1.5rem", gap: "1.5rem" }}>
                    <div className="glass-card" style={{ padding: "1.25rem", background: "rgba(255,255,255,0.015)" }}>
                      <h4 style={{ margin: "0 0 0.5rem 0", color: "#34d399", fontFamily: "Outfit", display: "flex", alignItems: "center", gap: "0.4rem" }}>
                        <span>✓</span> AI Evaluation Feedback
                      </h4>
                      <p style={{ margin: 0, fontSize: "0.85rem", color: "#cbd5e1" }}>
                        {qa.answer.evaluation.feedback}
                      </p>
                    </div>

                    <div className="glass-card" style={{ padding: "1.25rem", background: "rgba(255,255,255,0.015)" }}>
                      <h4 style={{ margin: "0 0 0.5rem 0", color: "#fbbf24", fontFamily: "Outfit", display: "flex", alignItems: "center", gap: "0.4rem" }}>
                        <span>💡</span> Review Recommendations
                      </h4>
                      <ul style={{ margin: 0, paddingLeft: "1.2rem", fontSize: "0.85rem", color: "#cbd5e1" }}>
                        {qa.answer.evaluation.suggestions.map((item, idx) => (
                          <li key={idx} style={{ marginBottom: "0.25rem" }}>{item}</li>
                        ))}
                      </ul>
                    </div>
                  </div>
                )}

                {/* Grounding Source Chunks Trace */}
                {qa.question.source_chunks && qa.question.source_chunks.length > 0 && (
                  <div style={{ marginTop: "1.5rem" }}>
                    <div style={{ fontSize: "0.75rem", color: "#64748b", fontWeight: 700, textTransform: "uppercase", marginBottom: "0.5rem" }}>
                      Retrieved Knowledge Base Grounding Reference Chunks
                    </div>
                    <div style={{ display: "flex", gap: "0.75rem", overflowX: "auto", paddingBottom: "0.5rem" }}>
                      {qa.question.source_chunks.map((chunk, cIdx) => (
                        <div
                          key={cIdx}
                          className="glass-card"
                          style={{
                            padding: "0.75rem",
                            fontSize: "0.75rem",
                            background: "rgba(255,255,255,0.01)",
                            minWidth: "220px",
                            maxWidth: "280px",
                          }}
                        >
                          <div style={{ display: "flex", justifyContent: "space-between", color: "#38bdf8", fontWeight: 700, marginBottom: "0.25rem" }}>
                            <span>📖 {chunk.doc}</span>
                            <span>Pg {chunk.page}</span>
                          </div>
                          <div style={{ color: "#94a3b8", whiteSpace: "normal" }}>
                            "{chunk.text}"
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Action Footer */}
      <div style={{ display: "flex", gap: "1rem", justifyContent: "flex-end" }}>
        <button className="btn btn-secondary" onClick={handleExportJSON}>
          📥 Export Scorecard JSON
        </button>
        <button className="btn btn-primary" onClick={resetSession}>
          🔄 Start New Interview
        </button>
      </div>
    </div>
  );
}
