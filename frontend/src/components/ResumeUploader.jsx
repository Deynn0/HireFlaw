import React, { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Link } from 'react-router-dom';
import { useResumeUpload } from '../hooks/useResumeUpload';

export default function ResumeUploader() {
  const { upload, uploading, job, candidate, error, reset } = useResumeUpload();

  const onDrop = useCallback(files => {
    if (files[0]) upload(files[0]);
  }, [upload]);

  const isCompleted = job?.status === 'completed';
  const isProcessing = uploading || job?.status === 'queued' || job?.status === 'processing';
  const candidateId = candidate?.id || job?.candidate_id;

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/plain': ['.txt'],
    },
    maxFiles: 1,
    disabled: isProcessing || isCompleted,
  });

  return (
    <div className="uploader-wrapper">
      {!job && !uploading && (
        <div {...getRootProps()} className={`dropzone ${isDragActive ? 'drag-active' : ''}`}>
          <input {...getInputProps()} />
          <div className="dropzone-inner">
            <span className="dropzone-icon">📄</span>
            <p>{isDragActive ? 'Drop the resume here...' : 'Drag & drop a resume here, or click to select'}</p>
            <small>Supports PDF, DOCX, or TXT — max 10 MB</small>
          </div>
        </div>
      )}

      {isProcessing && (
        <div className="processing-tracker">
          <div className="tracker-header">
            <div className="tracker-title">
              <span className="spinner" style={{ width: 18, height: 18, borderWidth: 2 }} />
              Parsing Resume & Extracting Intelligence...
            </div>
            {job?.job_id && (
              <span className="job-id">Job: {String(job.job_id).slice(0, 8)}…</span>
            )}
          </div>

          <div className="stepper">
            <div className="step-row">
              <span className="step-indicator step-done">✓</span>
              <span className="step-text">Resume file uploaded</span>
            </div>
            <div className="step-row">
              <span className={`step-indicator ${job?.status === 'processing' ? 'step-active' : 'step-pending'}`}>
                {job?.status === 'processing' ? '●' : '2'}
              </span>
              <span className={`step-text ${job?.status === 'processing' ? '' : 'pending'}`}>
                Extracting structured text & sections
              </span>
            </div>
            <div className="step-row">
              <span className="step-indicator step-pending">3</span>
              <span className="step-text pending">Normalizing skills & matching taxonomy</span>
            </div>
            <div className="step-row">
              <span className="step-indicator step-pending">4</span>
              <span className="step-text pending">Generating candidate profile</span>
            </div>
          </div>
        </div>
      )}

      {isCompleted && (
        <div className="candidate-success-card">
          <div className="success-banner">
            <span>✓</span> Resume Successfully Parsed & Profile Created!
          </div>

          <div className="candidate-preview-box">
            <div className="candidate-preview-top">
              <div className="avatar">
                {(candidate?.name || job?.parsed_data?.name || 'C')[0]}
              </div>
              <div className="card-info">
                <h3>{candidate?.name || job?.parsed_data?.name || 'Candidate Profile'}</h3>
                <p>{candidate?.email || job?.parsed_data?.email || 'Parsed Profile'}</p>
                {(candidate?.years_experience || job?.parsed_data?.experience?.length) ? (
                  <span className="exp-badge">
                    {candidate?.years_experience || (job?.parsed_data?.experience?.length * 1.5)}y experience
                  </span>
                ) : null}
              </div>
            </div>

            {(candidate?.summary || job?.parsed_data?.summary) && (
              <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginTop: '0.5rem', lineHeight: 1.4 }}>
                {candidate?.summary || job?.parsed_data?.summary}
              </p>
            )}

            {(candidate?.skills || job?.parsed_data?.skills)?.length > 0 && (
              <div className="candidate-skills-wrap">
                {(candidate?.skills || job?.parsed_data?.skills).slice(0, 8).map((skill, idx) => (
                  <span key={idx} className="skill-badge" style={{ borderColor: 'var(--accent)', color: 'var(--accent)' }}>
                    {typeof skill === 'string' ? skill : skill.name || skill.canonical_name || 'Skill'}
                  </span>
                ))}
              </div>
            )}
          </div>

          <div className="action-buttons">
            {candidateId && (
              <Link to={`/candidates/${candidateId}`} className="btn btn-primary">
                View Full Profile →
              </Link>
            )}
            {candidateId && (
              <Link to={`/matching?candidateId=${candidateId}`} className="btn btn-secondary">
                Match Against Jobs
              </Link>
            )}
            <button type="button" onClick={reset} className="btn btn-outline">
              Upload Another Resume
            </button>
          </div>
        </div>
      )}

      {error && (
        <div className="upload-status error" style={{ marginTop: '1rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <span>{error}</span>
          <button type="button" onClick={reset} className="btn btn-outline" style={{ padding: '0.2rem 0.6rem', fontSize: '0.8rem' }}>
            Try Again
          </button>
        </div>
      )}
    </div>
  );
}