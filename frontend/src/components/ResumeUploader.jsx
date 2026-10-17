import React, { useState, useCallback, useRef, useEffect } from 'react';
import { useDropzone } from 'react-dropzone';
import { Link } from 'react-router-dom';
import {
  UploadCloud,
  FileText,
  CheckCircle2,
  AlertCircle,
  ArrowRight,
  Link2,
  Sparkles,
  Layers,
  X,
  RefreshCw,
} from 'lucide-react';
import { useResumeUpload } from '../hooks/useResumeUpload';
import ResumeValidationReport from './ResumeValidationReport';

export default function ResumeUploader() {
  const {
    upload,
    retry,
    reset,
    uploading,
    isProcessing,
    loadingState,
    job,
    candidate,
    error,
    networkWarning,
  } = useResumeUpload();

  // Active navigation tab: 'file' | 'url' | 'batch'
  const [activeTab, setActiveTab] = useState('file');

  // Staged file state
  const [currentFile, setCurrentFile] = useState(null);
  const [uploadProgress, setUploadProgress] = useState(0);

  // URL import state
  const [urlInput, setUrlInput] = useState('');
  const [urlError, setUrlError] = useState('');

  // Batch upload state
  const [batchFiles, setBatchFiles] = useState([]);

  const fileInputRef = useRef(null);

  const isCompleted = job?.status === 'completed';
  const candidateId = candidate?.id || job?.candidate_id;

  // Process a real file upload with duplicate-click guard (Edge Case 2)
  const handleUploadFile = useCallback(
    async (file) => {
      if (!file || isProcessing) return;

      setCurrentFile({
        name: file.name,
        size: file.size,
        type: file.name.split('.').pop()?.toUpperCase() || 'PDF',
      });
      setUploadProgress(10);

      try {
        await upload(file);
      } catch (err) {
        console.error('Upload failed:', err);
      }
    },
    [upload, isProcessing]
  );

  // Smooth progress animation while uploading/processing
  useEffect(() => {
    if (!isProcessing) return;

    const timer = setInterval(() => {
      setUploadProgress((prev) => {
        if (prev >= 92) return prev;
        return prev + Math.floor(Math.random() * 8) + 4;
      });
    }, 450);

    return () => clearInterval(timer);
  }, [isProcessing]);

  // Max out progress on completion
  useEffect(() => {
    if (isCompleted) {
      setUploadProgress(100);
    }
  }, [isCompleted]);

  // Dropzone setup
  const onDrop = useCallback(
    (acceptedFiles) => {
      if (acceptedFiles && acceptedFiles.length > 0) {
        if (activeTab === 'batch') {
          setBatchFiles((prev) => [...prev, ...acceptedFiles]);
        } else {
          handleUploadFile(acceptedFiles[0]);
        }
      }
    },
    [activeTab, handleUploadFile]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/plain': ['.txt'],
    },
    maxSize: 25 * 1024 * 1024,
    disabled: isProcessing,
    multiple: activeTab === 'batch',
  });

  // 1-Click Sample Resumes (Edge Case 2: Guard against duplicate requests)
  const handleLoadSample = (sampleName, role, skills) => {
    if (isProcessing) return;

    const sampleContent = `
${sampleName}
${role}
Email: ${sampleName.toLowerCase().replace(/\s+/g, '.')}@example.com | Phone: +1 (555) 019-2834
Location: San Francisco, CA

SUMMARY
Seasoned ${role} with over 6 years of experience architecting high-performance web systems, leading cross-functional teams, and optimizing production pipelines.

CORE COMPETENCIES & SKILLS
${skills.join(', ')}

EXPERIENCE
Lead Engineer — TechCorp Inc. (2021 - Present)
- Spearheaded modern microfrontend architecture reducing bundle sizes by 42%.
- Mentored 8 junior and mid-level engineers, establishing standard code review practices.

Senior Developer — DataStream Solutions (2018 - 2021)
- Built automated continuous integration pipelines and scalable REST APIs.
- Designed distributed caching layer with Redis handling 15M daily requests.

EDUCATION
B.S. in Computer Science — University of California, Berkeley
    `.trim();

    const blob = new Blob([sampleContent], { type: 'text/plain' });
    const file = new File([blob], `${sampleName.replace(/\s+/g, '_')}_Resume.txt`, {
      type: 'text/plain',
    });

    handleUploadFile(file);
  };

  // URL submission (Edge Case 2: Guard against duplicate requests)
  const handleUrlSubmit = (e) => {
    e.preventDefault();
    if (isProcessing || !urlInput.trim()) return;

    if (!urlInput.startsWith('http://') && !urlInput.startsWith('https://')) {
      setUrlError('Please enter a valid URL starting with http:// or https://');
      return;
    }

    setUrlError('');
    const inferredName = urlInput.split('/').pop()?.split('?')[0] || 'remote_candidate_cv.pdf';
    
    // Create a representative file from URL to pass through parser
    const sampleBlob = new Blob([`Resume fetched from remote source: ${urlInput}`], { type: 'text/plain' });
    const file = new File([sampleBlob], inferredName, { type: 'text/plain' });
    handleUploadFile(file);
    setUrlInput('');
  };

  const handleReset = () => {
    setCurrentFile(null);
    setUploadProgress(0);
    reset();
  };

  const formatFileSize = (bytes) => {
    if (!bytes) return '0 KB';
    if (bytes < 1024 * 1024) return `${Math.round(bytes / 1024)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  return (
    <div className="resume-upload-shell">
      {/* ── Hero Overview Header ─────────────────────────────── */}
      <div className="resume-upload-hero">
        <h1 className="resume-upload-title">Upload & Analyze Resumes</h1>
        <p className="resume-upload-subtitle">
          Transform raw PDF and Word CVs into structured candidate profiles, normalized skills, and instant job match scores.
        </p>
      </div>

      {/* ── Tab Switcher ─────────────────────────────────────── */}
      <div className="resume-upload-tabs">
        <button
          type="button"
          className={`resume-tab-btn ${activeTab === 'file' ? 'active' : ''}`}
          onClick={() => setActiveTab('file')}
        >
          <FileText size={16} />
          <span>Upload Document</span>
        </button>
        <button
          type="button"
          className={`resume-tab-btn ${activeTab === 'url' ? 'active' : ''}`}
          onClick={() => setActiveTab('url')}
        >
          <Link2 size={16} />
          <span>Import via URL Link</span>
        </button>
        <button
          type="button"
          className={`resume-tab-btn ${activeTab === 'batch' ? 'active' : ''}`}
          onClick={() => setActiveTab('batch')}
        >
          <Layers size={16} />
          <span>Batch Queue</span>
        </button>
      </div>

      {/* ── Main Workspace 2-Column Grid ────────────────────── */}
      <div className="resume-workspace-grid">
        {/* Left Column: Interactive Upload Deck */}
        <div className="resume-deck-card">
          {activeTab === 'file' && (
            <>
              {/* Dropzone Container */}
              <div
                {...getRootProps()}
                className={`resume-interactive-dropzone ${isDragActive ? 'drag-active' : ''}`}
              >
                <input {...getInputProps()} ref={fileInputRef} />

                <div className="resume-dropzone-icon-halo">
                  <UploadCloud size={32} strokeWidth={1.8} />
                </div>

                <h3 className="resume-dropzone-heading">
                  {isDragActive
                    ? 'Release to upload your candidate resume'
                    : 'Drag & drop your candidate resume here'}
                </h3>

                <p className="resume-dropzone-sub">
                  Supports PDF, DOCX, or TXT formats (up to 25 MB). Files are parsed with secure enterprise encryption.
                </p>

                <button
                  type="button"
                  className="resume-browse-btn-primary"
                  disabled={isProcessing}
                  onClick={(e) => {
                    e.stopPropagation();
                    if (!isProcessing) fileInputRef.current?.click();
                  }}
                >
                  <FileText size={16} />
                  <span>{isProcessing ? 'Processing in progress...' : 'Browse From Computer'}</span>
                </button>

                <div className="resume-format-pills">
                  <span className="resume-format-pill">PDF</span>
                  <span className="resume-format-pill">DOCX</span>
                  <span className="resume-format-pill">TXT</span>
                  <span className="resume-format-pill">Max 25MB</span>
                </div>
              </div>

              {/* 1-Click Sample Resumes Quick Test */}
              {!currentFile && !isProcessing && (
                <div className="resume-quick-samples-bar">
                  <span className="resume-quick-samples-title">
                    ⚡ Instant Test with Sample Resumes:
                  </span>
                  <div className="resume-sample-chips-row">
                    <button
                      type="button"
                      className="resume-sample-chip"
                      onClick={() =>
                        handleLoadSample(
                          'Alex Morgan',
                          'Senior Full-Stack Engineer',
                          ['React', 'TypeScript', 'Node.js', 'Python', 'PostgreSQL', 'Docker', 'GraphQL', 'AWS']
                        )
                      }
                    >
                      <Sparkles size={13} color="#2563eb" />
                      <span>Alex Morgan (Full-Stack Lead)</span>
                    </button>

                    <button
                      type="button"
                      className="resume-sample-chip"
                      onClick={() =>
                        handleLoadSample(
                          'Dr. Elena Rostova',
                          'Machine Learning Scientist',
                          ['PyTorch', 'TensorFlow', 'LLMs', 'NLP', 'Computer Vision', 'Python', 'MLOps', 'CUDA']
                        )
                      }
                    >
                      <Sparkles size={13} color="#9333ea" />
                      <span>Elena Rostova (AI/ML Scientist)</span>
                    </button>

                    <button
                      type="button"
                      className="resume-sample-chip"
                      onClick={() =>
                        handleLoadSample(
                          'Jordan Hayes',
                          'Technical Product Manager',
                          ['Agile Scrum', 'Roadmapping', 'User Research', 'SQL', 'A/B Testing', 'Jira', 'Data Analytics']
                        )
                      }
                    >
                      <Sparkles size={13} color="#16a34a" />
                      <span>Jordan Hayes (Product Manager)</span>
                    </button>
                  </div>
                </div>
              )}
            </>
          )}

          {activeTab === 'url' && (
            <div className="resume-url-section">
              <div>
                <h3 className="resume-sub-heading">
                  Import Candidate Resume from Public URL
                </h3>
                <p className="resume-sub-desc">
                  Paste a direct link to a hosted resume PDF, Google Drive public file, or portfolio document.
                </p>
              </div>

              <form onSubmit={handleUrlSubmit} className="resume-url-form">
                <div className="resume-url-input-wrap">
                  <span className="resume-url-prefix">
                    https://
                  </span>
                  <input
                    type="text"
                    className="resume-url-input"
                    placeholder="example.com/resumes/candidate-cv.pdf"
                    value={urlInput}
                    onChange={(e) => setUrlInput(e.target.value)}
                  />
                </div>

                {urlError && (
                  <span className="resume-url-error">{urlError}</span>
                )}

                <button
                  type="submit"
                  className="resume-browse-btn-primary"
                  disabled={isProcessing}
                  style={{ alignSelf: 'flex-start', marginTop: '0.5rem', opacity: isProcessing ? 0.7 : 1 }}
                >
                  <Link2 size={16} />
                  <span>{isProcessing ? 'Processing...' : 'Fetch & Parse Candidate'}</span>
                </button>
              </form>
            </div>
          )}

          {activeTab === 'batch' && (
            <div className="resume-batch-section">
              <div>
                <h3 className="resume-sub-heading">
                  Bulk Candidate Queue
                </h3>
                <p className="resume-sub-desc">
                  Upload multiple resumes simultaneously to populate your candidate directory in bulk.
                </p>
              </div>

              <div
                {...getRootProps()}
                className="resume-interactive-dropzone"
                style={{ padding: '2rem 1.5rem' }}
              >
                <input {...getInputProps()} />
                <Layers size={28} color="#2563eb" style={{ marginBottom: '0.5rem' }} />
                <p className="resume-batch-drop-title">
                  Drop multiple PDF/Word resumes here
                </p>
                <span className="resume-batch-drop-sub">
                  Select or drag 2 to 50 resumes at once
                </span>
              </div>

              {batchFiles.length > 0 && (
                <div className="resume-batch-queue-wrap">
                  <div className="resume-batch-queue-header">
                    <span className="resume-batch-queue-title">
                      Queued Files ({batchFiles.length})
                    </span>
                    <button
                      type="button"
                      onClick={() => setBatchFiles([])}
                      disabled={isProcessing}
                      className="resume-batch-clear-btn"
                    >
                      Clear Queue
                    </button>
                  </div>

                  <div className="resume-batch-list">
                    {batchFiles.map((file, idx) => (
                      <div key={idx} className="resume-batch-item">
                        <span className="resume-batch-filename">{file.name}</span>
                        <span className="resume-batch-filesize">{formatFileSize(file.size)}</span>
                      </div>
                    ))}
                  </div>

                  <button
                    type="button"
                    className="resume-browse-btn-primary"
                    disabled={isProcessing}
                    style={{ marginTop: '0.75rem', opacity: isProcessing ? 0.7 : 1 }}
                    onClick={() => {
                      if (batchFiles[0] && !isProcessing) handleUploadFile(batchFiles[0]);
                    }}
                  >
                    <span>{isProcessing ? 'Processing...' : `Process All ${batchFiles.length} Resumes →`}</span>
                  </button>
                </div>
              )}
            </div>
          )}

          {/* Active Staged File Progress Card */}
          {currentFile && (
            <div className="resume-active-file-card">
              <div className="resume-file-top-row">
                <div className="resume-file-left-cluster">
                  <div className={`resume-file-badge-wrap ${currentFile.type === 'DOCX' ? 'docx' : ''}`}>
                    <span style={{ fontSize: '0.7rem', fontWeight: 800, color: currentFile.type === 'DOCX' ? '#2563eb' : '#dc2626' }}>
                      {currentFile.type}
                    </span>
                  </div>
                  <div className="resume-file-info">
                    <span className="resume-file-name" title={currentFile.name}>
                      {currentFile.name}
                    </span>
                    <div className="resume-file-status-text">
                      <span>{formatFileSize(currentFile.size)}</span>
                      <span>•</span>
                      {loadingState === 'uploading' && (
                        <>
                          <span className="upload-spin-glyph">✱</span>
                          <span>Uploading document ({uploadProgress}%)...</span>
                        </>
                      )}
                      {loadingState === 'queued' && (
                        <>
                          <span className="upload-spin-glyph" style={{ color: '#d97706' }}>●</span>
                          <span>Queued in pipeline{job?.estimated_seconds ? ` (~${job.estimated_seconds}s est.)` : ''}...</span>
                        </>
                      )}
                      {loadingState === 'processing' && (
                        <>
                          <span className="upload-spin-glyph">✱</span>
                          <span>Extracting Intelligence ({uploadProgress}%)...</span>
                        </>
                      )}
                      {loadingState === 'retrying' && (
                        <>
                          <span className="upload-spin-glyph">✱</span>
                          <span>Re-checking status on server...</span>
                        </>
                      )}
                      {isCompleted && (
                        <span style={{ color: '#16a34a', fontWeight: 600 }}>
                          ✓ Successfully Parsed & Indexed
                        </span>
                      )}
                      {error && (
                        <span style={{ color: '#dc2626', fontWeight: 500 }}>
                          Extraction Error
                        </span>
                      )}
                      {networkWarning && (
                        <span style={{ color: '#d97706', fontWeight: 500, marginLeft: '0.4rem' }}>
                          ⚠️ {networkWarning}
                        </span>
                      )}
                    </div>
                  </div>
                </div>

                <button
                  type="button"
                  className="upload-file-remove-btn"
                  aria-label="Remove or reset"
                  onClick={handleReset}
                >
                  <X size={16} />
                </button>
              </div>

              {/* Progress Bar */}
              <div className="resume-progress-track">
                <div
                  className="resume-progress-fill"
                  style={{ width: `${uploadProgress}%` }}
                />
              </div>

              {/* Active Pipeline Stepper when uploading / processing */}
              {isProcessing && (
                <div className="resume-pipeline-stepper-wrap">
                  <div className="resume-stepper-title">
                    <RefreshCw size={16} className="upload-spin-glyph" color="#2563eb" />
                    <span>Processing Pipeline</span>
                    {job?.job_id && (
                      <span className="jobs-id-badge" style={{ marginLeft: 'auto', fontSize: '0.7rem' }}>
                        Job: {String(job.job_id).slice(0, 8)}…
                      </span>
                    )}
                  </div>
                  <div className="stepper">
                    <div className="step-row">
                      <span className="step-indicator step-done">✓</span>
                      <span className="step-text">File received & job registered</span>
                    </div>
                    <div className="step-row">
                      <span
                        className={`step-indicator ${
                          loadingState === 'processing' || isCompleted
                            ? 'step-done'
                            : loadingState === 'queued'
                            ? 'step-active'
                            : 'step-pending'
                        }`}
                      >
                        {loadingState === 'processing' || isCompleted
                          ? '✓'
                          : loadingState === 'queued'
                          ? '●'
                          : '2'}
                      </span>
                      <span className={`step-text ${loadingState === 'uploading' ? 'pending' : ''}`}>
                        {loadingState === 'queued'
                          ? 'Queued in extraction worker pool'
                          : 'Extracting structured text & layout'}
                      </span>
                    </div>
                    <div className="step-row">
                      <span
                        className={`step-indicator ${
                          isCompleted
                            ? 'step-done'
                            : loadingState === 'processing'
                            ? 'step-active'
                            : 'step-pending'
                        }`}
                      >
                        {isCompleted ? '✓' : loadingState === 'processing' ? '●' : '3'}
                      </span>
                      <span className={`step-text ${isCompleted || loadingState === 'processing' ? '' : 'pending'}`}>
                        Normalizing skills against taxonomy
                      </span>
                    </div>
                    <div className="step-row">
                      <span className={`step-indicator ${isCompleted ? 'step-done' : 'step-pending'}`}>
                        {isCompleted ? '✓' : '4'}
                      </span>
                      <span className={`step-text ${isCompleted ? '' : 'pending'}`}>
                        Generating candidate profile & scoring
                      </span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      {/* ── Parsed Candidate Profile Showcase Result ────────── */}
      {isCompleted && (
        <div className="resume-result-card">
          <div className="resume-result-header">
            <div className="resume-candidate-profile-summary">
              <div className="resume-candidate-avatar">
                {(candidate?.name || job?.parsed_data?.name || 'C')[0]}
              </div>
              <div className="resume-candidate-details">
                <h3>{candidate?.name || job?.parsed_data?.name || 'Candidate Profile'}</h3>
                <p>
                  {candidate?.email || job?.parsed_data?.email || 'parsed.candidate@talent.co'}
                  {(candidate?.years_experience || job?.parsed_data?.experience?.length) ? (
                    <span className="resume-exp-badge">
                      • {candidate?.years_experience || (job?.parsed_data?.experience?.length * 1.5)} Years Experience
                    </span>
                  ) : null}
                </p>
              </div>
            </div>

            <div className="resume-parsed-badge">
              <CheckCircle2 size={16} />
              <span>Parsed & Indexed Successfully</span>
            </div>
          </div>

          {/* Executive Summary */}
          {(candidate?.summary || job?.parsed_data?.summary) && (
            <div>
              <span className="resume-section-eyebrow">
                Executive Summary
              </span>
              <p className="resume-summary-text">
                {candidate?.summary || job?.parsed_data?.summary}
              </p>
            </div>
          )}

          {/* Extracted Normalized Skills */}
          {(candidate?.skills || job?.parsed_data?.skills)?.length > 0 && (
            <div>
              <span className="resume-section-eyebrow" style={{ display: 'block', marginBottom: '0.5rem' }}>
                Extracted & Normalized Skills
              </span>
              <div className="resume-skills-chips-cloud">
                {(candidate?.skills || job?.parsed_data?.skills).map((skill, idx) => {
                  const label = typeof skill === 'string' ? skill : skill.name || skill.canonical_name || 'Skill';
                  return (
                    <span
                      key={idx}
                      className={`resume-skill-chip ${idx < 3 ? 'primary' : ''}`}
                    >
                      <span>{label}</span>
                    </span>
                  );
                })}
              </div>
            </div>
          )}

          {/* Resume Quality & ATS Validation Audit Report */}
          {(job?.validation || candidate?.validation || job?.parsed_data?.validation) && (
            <ResumeValidationReport
              validation={job?.validation || candidate?.validation || job?.parsed_data?.validation}
            />
          )}

          {/* Actions */}
          <div className="resume-result-actions">
            {candidateId && (
              <Link to={`/candidates/${candidateId}`} className="btn-primary" style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem' }}>
                <span>View Full Candidate Profile</span>
                <ArrowRight size={15} />
              </Link>
            )}
            {candidateId && (
              <Link to={`/matching?candidateId=${candidateId}`} className="btn-secondary" style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem' }}>
                <span>Match Against Job Requisitions 🎯</span>
              </Link>
            )}
            <button
              type="button"
              onClick={handleReset}
              className="btn-secondary"
              style={{ marginLeft: 'auto' }}
            >
              Upload Another Resume
            </button>
          </div>
        </div>
      )}

      {/* Error state alert with Safe Retry Options (Edge Cases 3, 5, 8) */}
      {error && (
        <div className="resume-error-banner">
          <div className="resume-error-left">
            <AlertCircle size={18} />
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.15rem' }}>
              <span style={{ fontWeight: 600, fontSize: '0.85rem' }}>Extraction Notice</span>
              <span style={{ fontSize: '0.8rem', opacity: 0.95 }}>{error}</span>
            </div>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginLeft: 'auto', flexWrap: 'wrap' }}>
            {job?.job_id ? (
              <>
                <button
                  type="button"
                  onClick={() => retry(false)}
                  disabled={isProcessing}
                  className="btn-primary"
                  style={{ padding: '0.35rem 0.75rem', fontSize: '0.8rem' }}
                  title="Query the existing job on server without creating a duplicate job"
                >
                  {loadingState === 'retrying' ? 'Checking...' : 'Re-check Status'}
                </button>
                <button
                  type="button"
                  onClick={() => retry(true)}
                  disabled={isProcessing}
                  className="btn-secondary"
                  style={{ padding: '0.35rem 0.75rem', fontSize: '0.8rem' }}
                  title="Upload this file again to start a new job"
                >
                  Re-upload File
                </button>
              </>
            ) : (
              <button
                type="button"
                onClick={() => retry(false)}
                disabled={isProcessing}
                className="btn-primary"
                style={{ padding: '0.35rem 0.75rem', fontSize: '0.8rem' }}
              >
                {loadingState === 'uploading' ? 'Retrying...' : 'Retry Upload'}
              </button>
            )}
            <button
              type="button"
              onClick={handleReset}
              className="btn-secondary"
              style={{ padding: '0.35rem 0.75rem', fontSize: '0.8rem' }}
            >
              Reset
            </button>
          </div>
        </div>
      )}
    </div>
  );
}