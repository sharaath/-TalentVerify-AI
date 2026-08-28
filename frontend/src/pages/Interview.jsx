import React, { useState } from "react";
import { useSession } from "../state/SessionContext";

export default function Interview() {
  const { currentQuestion, submitAnswer, loading, evaluations } = useSession();
  const [answerText, setAnswerText] = useState("");

  const handleAnswerSubmit = () => {
    if (answerText.trim().length >= 5) {
      submitAnswer(answerText.trim());
      setAnswerText("");
    }
  };

  const wordCount = answerText.trim() === "" ? 0 : answerText.trim().split(/\s+/).length;

  return (
    <div className="glass-card">
      <h1>Technical Interview Session</h1>
      <p className="subtitle" style={{ marginBottom: "2rem" }}>
        Answer each question with detail. The next question will adapt based on your response.
      </p>

      {loading ? (
        <div className="loading-overlay" style={{ padding: "4rem 0" }}>
          <div className="spinner"></div>
          <p style={{ fontWeight: 600, color: "#818cf8" }}>
            Evaluating your response and retrieving contextual focus...
          </p>
        </div>
      ) : (
        currentQuestion && (
          <div className="interview-split">
            {/* Left side - Question and Textarea */}
            <div className="chat-box">
              <div className="question-bubble">
                <div className="question-meta">
                  <div className="meta-item">
                    <span>📌</span> Question {currentQuestion.question_order} of 5
                  </div>
                  <div className="meta-item">
                    <span>🏷️</span> Topic: <span className="meta-tag">{currentQuestion.topic || "Core Technical"}</span>
                  </div>
                  <div className="meta-item">
                    <span>🔥</span> Level: <span className="meta-tag">{currentQuestion.difficulty || "Intermediate"}</span>
                  </div>
                </div>
                <div className="question-text">{currentQuestion.question_text}</div>
              </div>

              <div>
                <textarea
                  className="answer-area"
                  placeholder="Type your structured technical explanation here... (be specific, mention architecture details, trade-offs, and implementation commands)"
                  value={answerText}
                  onChange={(e) => setAnswerText(e.target.value)}
                  disabled={loading}
                />
                <div className="answer-char-count">
                  <span>
                    {wordCount} words | {answerText.length} characters (min 5 characters)
                  </span>
                </div>
              </div>

              <div style={{ display: "flex", justifyContent: "flex-end" }}>
                <button
                  className="btn btn-primary"
                  onClick={handleAnswerSubmit}
                  disabled={answerText.trim().length < 5 || loading}
                >
                  Submit Response & Next ➔
                </button>
              </div>
            </div>

            {/* Right side - RAG Traceability */}
            <div className="source-panel">
              <h3 style={{ fontFamily: "Outfit", fontSize: "1.1rem", fontWeight: 700, margin: "0 0 0.5rem 0", color: "#38bdf8", display: "flex", alignItems: "center", gap: "0.4rem" }}>
                <span>🔍</span> Grounded Reference Sources
              </h3>
              <p style={{ fontSize: "0.8rem", color: "#64748b", margin: "0 0 1rem 0", lineHeight: "1.4" }}>
                The active question was generated using retrieval vectors querying the following local knowledge base chunks:
              </p>

              {currentQuestion.source_chunks && currentQuestion.source_chunks.length > 0 ? (
                currentQuestion.source_chunks.map((chunk, idx) => (
                  <div key={chunk.id || idx} className="source-card">
                    <div className="source-card-header">
                      <span>📖 {chunk.doc}</span>
                      <span>Page {chunk.page}</span>
                    </div>
                    <div style={{ color: "#cbd5e1" }}>
                      "{chunk.text}"
                    </div>
                  </div>
                ))
              ) : (
                <div style={{ fontSize: "0.85rem", color: "#64748b", fontStyle: "italic", textAlign: "center", padding: "2rem", border: "1px dashed rgba(255,255,255,0.05)", borderRadius: "12px" }}>
                  No source context chunks available for this question.
                </div>
              )}
            </div>
          </div>
        )
      )}
    </div>
  );
}
