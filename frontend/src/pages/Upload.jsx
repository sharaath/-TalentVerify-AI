import React, { useState, useRef } from "react";
import { useSession } from "../state/SessionContext";

export default function Upload() {
  const { uploadResume, loading, error, setError } = useSession();
  const [isDragging, setIsDragging] = useState(false);
  const fileInputRef = useRef(null);

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    setError(null);
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      validateAndUpload(files[0]);
    }
  };

  const handleFileChange = (e) => {
    setError(null);
    const files = e.target.files;
    if (files.length > 0) {
      validateAndUpload(files[0]);
    }
  };

  const validateAndUpload = (file) => {
    if (!file.name.toLowerCase().endsWith(".pdf")) {
      setError("Please upload a PDF document. Other file formats are not supported.");
      return;
    }
    uploadResume(file);
  };

  const triggerFileSelect = () => {
    fileInputRef.current.click();
  };

  return (
    <div className="glass-card">
      <h1>AI Technical Screening</h1>
      <p className="subtitle">
        Upload your resume in PDF format to begin. Our parser will extract your skills, target technologies, and domain exposure to customize your interview experience.
      </p>

      {loading ? (
        <div className="loading-overlay">
          <div className="spinner"></div>
          <p style={{ fontWeight: 600, color: "#818cf8" }}>Parsing resume & extracting skills...</p>
        </div>
      ) : (
        <div
          className={`upload-dropzone ${isDragging ? "dragging" : ""}`}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          onClick={triggerFileSelect}
        >
          <div className="upload-icon">📂</div>
          <div>
            <p style={{ fontSize: "1.1rem", fontWeight: 700, margin: "0 0 0.5rem 0" }}>
              Drag and drop your PDF resume here
            </p>
            <p style={{ color: "#64748b", margin: 0, fontSize: "0.9rem" }}>
              or click to browse local files
            </p>
          </div>
          <input
            type="file"
            className="file-input"
            accept=".pdf"
            ref={fileInputRef}
            onChange={handleFileChange}
          />
        </div>
      )}
    </div>
  );
}
