import React, { useState } from "react";
import { useSession } from "../state/SessionContext";

const AVAILABLE_ROLES = [
  {
    name: "Backend Engineer",
    description: "Evaluates SQL database optimizations, locking mechanisms, distributed systems, API safety, and concurrency models.",
  },
  {
    name: "AI/ML Engineer",
    description: "Evaluates deep learning, Transformer architectures, multi-head attention, loss functions, quantization, and vector databases.",
  },
  {
    name: "Data Scientist",
    description: "Evaluates statistical modeling, statistical power in hypothesis testing, dimensionality reduction (PCA), and ensemble classifiers.",
  },
];

export default function RoleSelect() {
  const { resumeData, startInterview, loading } = useSession();
  const [selectedRole, setSelectedRole] = useState(AVAILABLE_ROLES[0].name);

  const handleStart = () => {
    if (selectedRole) {
      startInterview(selectedRole);
    }
  };

  return (
    <div className="glass-card">
      <h1>Select Your Target Role</h1>
      <p className="subtitle">
        Review your parsed resume metrics and pick the target position you are interviewing for today.
      </p>

      {loading ? (
        <div className="loading-overlay">
          <div className="spinner"></div>
          <p style={{ fontWeight: 600, color: "#818cf8" }}>
            Initializing vector store query and generating first question...
          </p>
        </div>
      ) : (
        <div className="grid-2">
          {/* Left panel - Target Roles list */}
          <div>
            <h3 style={{ fontFamily: "Outfit", fontSize: "1.2rem", marginBottom: "1.25rem" }}>
              Available Tracks
            </h3>
            {AVAILABLE_ROLES.map((role) => (
              <div
                key={role.name}
                className={`role-option ${selectedRole === role.name ? "selected" : ""}`}
                onClick={() => setSelectedRole(role.name)}
              >
                <div>
                  <div className="role-name">{role.name}</div>
                  <div className="role-desc">{role.description}</div>
                </div>
                <div style={{ paddingLeft: "1rem" }}>
                  <input
                    type="radio"
                    checked={selectedRole === role.name}
                    onChange={() => setSelectedRole(role.name)}
                    style={{ accentColor: "#6366f1", width: "18px", height: "18px" }}
                  />
                </div>
              </div>
            ))}

            <button
              className="btn btn-primary"
              style={{ width: "100%", marginTop: "1.5rem" }}
              onClick={handleStart}
              disabled={!selectedRole}
            >
              Start Technical Interview
            </button>
          </div>

          {/* Right panel - Resume Preview sidebar */}
          <div className="preview-sidebar">
            <div className="preview-title">
              <span>📄</span> Parsed Resume Metadata
            </div>
            
            <div style={{ marginBottom: "1.25rem" }}>
              <div style={{ fontSize: "0.8rem", color: "#64748b", fontWeight: 700, textTransform: "uppercase", marginBottom: "0.4rem" }}>
                Source Document
              </div>
              <div style={{ fontSize: "0.95rem", fontWeight: 600, color: "#f1f5f9" }}>
                {resumeData?.filename}
              </div>
            </div>

            <div style={{ marginBottom: "1rem" }}>
              <div style={{ fontSize: "0.8rem", color: "#64748b", fontWeight: 700, textTransform: "uppercase", marginBottom: "0.5rem" }}>
                Technologies & Tools
              </div>
              <div className="tag-list">
                {resumeData?.technologies && resumeData.technologies.length > 0 ? (
                  resumeData.technologies.map((tech) => (
                    <span key={tech} className="tag tag-tech">
                      {tech}
                    </span>
                  ))
                ) : (
                  <span style={{ fontSize: "0.85rem", color: "#64748b" }}>None detected</span>
                )}
              </div>
            </div>

            <div style={{ marginBottom: "1rem" }}>
              <div style={{ fontSize: "0.8rem", color: "#64748b", fontWeight: 700, textTransform: "uppercase", marginBottom: "0.5rem" }}>
                Methodologies & Skills
              </div>
              <div className="tag-list">
                {resumeData?.skills && resumeData.skills.length > 0 ? (
                  resumeData.skills.map((skill) => (
                    <span key={skill} className="tag">
                      {skill}
                    </span>
                  ))
                ) : (
                  <span style={{ fontSize: "0.85rem", color: "#64748b" }}>None detected</span>
                )}
              </div>
            </div>

            <div>
              <div style={{ fontSize: "0.8rem", color: "#64748b", fontWeight: 700, textTransform: "uppercase", marginBottom: "0.5rem" }}>
                Domains of Exposure
              </div>
              <div className="tag-list">
                {resumeData?.domains && resumeData.domains.length > 0 ? (
                  resumeData.domains.map((domain) => (
                    <span key={domain} className="tag tag-domain">
                      {domain}
                    </span>
                  ))
                ) : (
                  <span style={{ fontSize: "0.85rem", color: "#64748b" }}>None detected</span>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
