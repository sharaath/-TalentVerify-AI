const API_BASE_URL = "http://localhost:8000/api";

async function def_fetch(endpoint, options = {}) {
  const url = `${API_BASE_URL}${endpoint}`;
  
  // Set JSON content-type by default unless we are sending FormData (for files)
  const headers = {
    ...options.headers,
  };
  
  if (!(options.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
  }

  const response = await fetch(url, {
    ...options,
    headers,
  });

  if (!response.ok) {
    let errorMessage = "An error occurred on the server.";
    try {
      const errData = await response.json();
      errorMessage = errData.detail || errorMessage;
    } catch (e) {
      // Failed to parse JSON error
    }
    throw new Error(errorMessage);
  }

  return response.json();
}

export const api = {
  uploadResume: async (file) => {
    const formData = new FormData();
    formData.append("file", file);
    return def_fetch("/resume/upload", {
      method: "POST",
      body: formData,
    });
  },

  startSession: async (resumeId, targetRole) => {
    return def_fetch("/session/start", {
      method: "POST",
      body: JSON.stringify({
        resume_id: resumeId,
        target_role: targetRole,
      }),
    });
  },

  submitAnswer: async (sessionId, questionId, answerText) => {
    return def_fetch(`/interview/${sessionId}/answer`, {
      method: "POST",
      body: JSON.stringify({
        question_id: questionId,
        answer_text: answerText,
      }),
    });
  },

  getSessionSummary: async (sessionId) => {
    return def_fetch(`/session/${sessionId}/summary`, {
      method: "GET",
    });
  },
  
  getHealth: async () => {
    return fetch("http://localhost:8000/health").then(res => res.json());
  }
};
