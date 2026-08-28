import React, { createContext, useState, useContext } from "react";
import { api } from "../api/client";

const SessionContext = createContext();

export const useSession = () => useContext(SessionContext);

export const SessionProvider = ({ children }) => {
  const [stage, setStage] = useState("upload"); // upload, role_select, interview, summary
  const [resumeData, setResumeData] = useState(null);
  const [sessionId, setSessionId] = useState(null);
  const [currentQuestion, setCurrentQuestion] = useState(null);
  const [evaluations, setEvaluations] = useState([]);
  const [summaryData, setSummaryData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const uploadResume = async (file) => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.uploadResume(file);
      setResumeData(data);
      setStage("role_select");
    } catch (err) {
      setError(err.message || "Failed to upload and parse resume.");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const startInterview = async (role) => {
    if (!resumeData) return;
    setLoading(true);
    setError(null);
    try {
      const data = await api.startSession(resumeData.id, role);
      setSessionId(data.session_id);
      setCurrentQuestion(data.first_question);
      setEvaluations([]);
      setStage("interview");
    } catch (err) {
      setError(err.message || "Failed to start interview session.");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const submitAnswer = async (answerText) => {
    if (!sessionId || !currentQuestion) return;
    setLoading(true);
    setError(null);
    try {
      const data = await api.submitAnswer(sessionId, currentQuestion.id, answerText);
      
      // Save this question's evaluation
      setEvaluations((prev) => [
        ...prev,
        {
          question: currentQuestion,
          answer: answerText,
          evaluation: data.evaluation,
        },
      ]);

      if (data.status === "COMPLETED" || !data.next_question) {
        // Fetch summary directly to show on summary screen
        await loadSummary();
      } else {
        // Move to next question
        setCurrentQuestion(data.next_question);
      }
    } catch (err) {
      setError(err.message || "Failed to submit answer.");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const loadSummary = async () => {
    if (!sessionId) return;
    setLoading(true);
    setError(null);
    try {
      const data = await api.getSessionSummary(sessionId);
      setSummaryData(data);
      setStage("summary");
    } catch (err) {
      setError(err.message || "Failed to load interview summary.");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const resetSession = () => {
    setStage("upload");
    setResumeData(null);
    setSessionId(null);
    setCurrentQuestion(null);
    setEvaluations([]);
    setSummaryData(null);
    setError(null);
    setLoading(false);
  };

  return (
    <SessionContext.Provider
      value={{
        stage,
        setStage,
        resumeData,
        sessionId,
        currentQuestion,
        evaluations,
        summaryData,
        loading,
        error,
        uploadResume,
        startInterview,
        submitAnswer,
        loadSummary,
        resetSession,
        setError,
      }}
    >
      {children}
    </SessionContext.Provider>
  );
};
