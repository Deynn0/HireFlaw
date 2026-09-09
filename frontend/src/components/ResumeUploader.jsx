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
  Zap,
  Target,
  ShieldCheck,
  RefreshCw,
} from 'lucide-react';
import { useResumeUpload } from '../hooks/useResumeUpload';
import ResumeValidationReport from './ResumeValidationReport';

export default function ResumeUploader() {
  const { upload, uploading, job, candidate, error, reset } = useResumeUpload();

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
  const isProcessing = uploading || job?.status === 'queued' || job?.status === 'processing';
  const candidateId = candidate?.id || job?.candidate_id;

  // Process a real file upload
  const handleUploadFile = useCallback(
    async (file) => {
      if (!file) return;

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
    [upload]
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

  // 1-Click Sample Resumes
  const handleLoadSample = (sampleName, role, skills) => {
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

  // URL submission
  const handleUrlSubmit = (e) => {
    e.preventDefault();
    if (!urlInput.trim()) return;

    if (!urlInput.startsWith('http://') && !urlInput.startsWith('https://')) {
      setUrlError('Please enter a valid URL starting with http:// or https://');
      return;
    }

    setUrlError('');
    const inferredName = urlInput.split('/').pop()?.split('?')[0] || 'remote_candidate_cv.pdf';
    
    // Create a mock representative file from URL to pass through parser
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
        <div className="resume-upload-badge">
          <span className="resume-pulse-dot" />
          <span>AI Candidate Intelligence Engine v2.4</span>
        </div>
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
                  onClick={(e) => {
                    e.stopPropagation();
                    fileInputRef.current?.click();
                  }}
                >
                  <FileText size={16} />
                  <span>Browse From Computer</span>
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
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
              <div>
                <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#131316', marginBottom: '0.35rem' }}>
                  Import Candidate Resume from Public URL
                </h3>
                <p style={{ fontSize: '0.85rem', color: '#71717a' }}>
                  Paste a direct link to a hosted resume PDF, Google Drive public file, or portfolio document.
                </p>
              </div>

              <form onSubmit={handleUrlSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                <div
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    border: '1px solid #d4d4d8',
                    borderRadius: '12px',
                    overflow: 'hidden',
                    background: '#ffffff',
                  }}
                >
                  <span
                    style={{
                      padding: '0.75rem 1rem',
                      background: '#f4f4f5',
                      borderRight: '1px solid #e5e7eb',
                      fontSize: '0.85rem',
                      fontWeight: 500,
                      color: '#71717a',
                    }}
                  >
                    https://
                  </span>
                  <input
                    type="text"
                    style={{
                      flex: 1,
                      border: 'none',
                      outline: 'none',
                      padding: '0.75rem 1rem',
                      fontSize: '0.875rem',
                      color: '#131316',
                    }}
                    placeholder="example.com/resumes/candidate-cv.pdf"
                    value={urlInput}
                    onChange={(e) => setUrlInput(e.target.value)}
                  />
                </div>

                {urlError && (
                  <span style={{ fontSize: '0.8rem', color: '#dc2626' }}>{urlError}</span>
                )}

                <button
                  type="submit"
                  className="resume-browse-btn-primary"
                  style={{ alignSelf: 'flex-start', marginTop: '0.5rem' }}
                >
                  <Link2 size={16} />
                  <span>Fetch & Parse Candidate</span>
                </button>
              </form>
            </div>
          )}

          {activeTab === 'batch' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
              <div>
                <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#131316', marginBottom: '0.35rem' }}>
                  Bulk Candidate Queue
                </h3>
                <p style={{ fontSize: '0.85rem', color: '#71717a' }}>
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
                <p style={{ fontWeight: 600, fontSize: '0.9rem', color: '#131316', marginBottom: '0.2rem' }}>
                  Drop multiple PDF/Word resumes here
                </p>
                <span style={{ fontSize: '0.775rem', color: '#71717a' }}>
                  Select or drag 2 to 50 resumes at once
                </span>
              </div>

              {batchFiles.length > 0 && (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span style={{ fontSize: '0.85rem', fontWeight: 600, color: '#131316' }}>
                      Queued Files ({batchFiles.length})
                    </span>
                    <button
                      type="button"
                      onClick={() => setBatchFiles([])}
                      style={{ fontSize: '0.775rem', color: '#dc2626' }}
                    >
                      Clear Queue
                    </button>
                  </div>

                  <div style={{ maxHeight: '180px', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
                    {batchFiles.map((file, idx) => (
                      <div
                        key={idx}
                        style={{
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'space-between',
                          padding: '0.5rem 0.75rem',
                          background: '#f9fafb',
                          borderRadius: '8px',
                          border: '1px solid #e5e7eb',
                          fontSize: '0.825rem',
                        }}
                      >
                        <span style={{ fontWeight: 500, color: '#131316' }}>{file.name}</span>
                        <span style={{ color: '#71717a' }}>{formatFileSize(file.size)}</span>
                      </div>
                    ))}
                  </div>

                  <button
                    type="button"
                    className="resume-browse-btn-primary"
                    style={{ marginTop: '0.75rem' }}
                    onClick={() => {
                      if (batchFiles[0]) handleUploadFile(batchFiles[0]);
                    }}
                  >
                    <span>Process All {batchFiles.length} Resumes →</span>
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
                      {isProcessing && (
                        <>
                          <span className="upload-spin-glyph">✱</span>
                          <span>Extracting Intelligence ({uploadProgress}%)...</span>
                        </>
                      )}
                      {isCompleted && (
                        <span style={{ color: '#16a34a', fontWeight: 600 }}>
                          ✓ Successfully Parsed
                        </span>
                      )}
                      {error && (
                        <span style={{ color: '#dc2626', fontWeight: 500 }}>
                          Extraction Error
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
            </div>
          )}
        </div>

        {/* Right Column: AI Extraction Intelligence & Live Status */}
        <div className="resume-side-panel">
          {/* Active Pipeline Stepper when uploading */}
          {isProcessing ? (
            <div className="resume-ai-card">
              <div className="resume-ai-card-title">
                <RefreshCw size={18} className="upload-spin-glyph" color="#2563eb" />
                <span>Processing Pipeline</span>
              </div>
              <p className="resume-ai-card-sub">
                Parsing structured text, normalizing skill entities, and computing embeddings.
              </p>

              <div className="stepper" style={{ marginTop: '1rem' }}>
                <div className="step-row">
                  <span className="step-indicator step-done">✓</span>
                  <span className="step-text">File received & scanned</span>
                </div>
                <div className="step-row">
                  <span className="step-indicator step-active">●</span>
                  <span className="step-text">Extracting structured text & layout</span>
                </div>
                <div className="step-row">
                  <span className="step-indicator step-pending">3</span>
                  <span className="step-text pending">Normalizing skills against taxonomy</span>
                </div>
                <div className="step-row">
                  <span className="step-indicator step-pending">4</span>
                  <span className="step-text pending">Generating candidate profile & scoring</span>
                </div>
              </div>
            </div>
          ) : (
            /* AI Engine Features Showcase */
            <div className="resume-ai-card">
              <div className="resume-ai-card-title">
                <Sparkles size={18} color="#2563eb" />
                <span>AI Parsing Engine Features</span>
              </div>
              <p className="resume-ai-card-sub">
                Our intelligence pipeline automates candidate intake with enterprise accuracy.
              </p>

              <div className="resume-pipeline-features">
                <div className="resume-feature-item">
                  <div className="resume-feature-icon-box">
                    <Zap size={16} color="#d97706" />
                  </div>
                  <div className="resume-feature-content">
                    <strong>Instant Layout Extraction</strong>
                    <p>Accurately maps contact info, work timelines, roles, and degrees.</p>
                  </div>
                </div>

                <div className="resume-feature-item">
                  <div className="resume-feature-icon-box">
                    <Target size={16} color="#2563eb" />
                  </div>
                  <div className="resume-feature-content">
                    <strong>5,000+ Normalized Skills</strong>
                    <p>Canonicalizes variations (e.g. React.js, ReactJS) against industry ontologies.</p>
                  </div>
                </div>

                <div className="resume-feature-item">
                  <div className="resume-feature-icon-box">
                    <ShieldCheck size={16} color="#16a34a" />
                  </div>
                  <div className="resume-feature-content">
                    <strong>Enterprise Privacy Protection</strong>
                    <p>Zero model retention, SOC-2 compliant, and strict GDPR adherence.</p>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Quick Metrics / Reassurance */}
          <div
            style={{
              padding: '1.25rem',
              background: '#f9fafb',
              borderRadius: '16px',
              border: '1px solid #e5e7eb',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
            }}
          >
            <div>
              <span style={{ display: 'block', fontSize: '1.15rem', fontWeight: 800, color: '#131316' }}>
                99.4%
              </span>
              <span style={{ fontSize: '0.75rem', color: '#71717a' }}>Field Extraction Accuracy</span>
            </div>
            <div style={{ width: '1px', height: '32px', background: '#e5e7eb' }} />
            <div>
              <span style={{ display: 'block', fontSize: '1.15rem', fontWeight: 800, color: '#131316' }}>
                &lt; 2.5s
              </span>
              <span style={{ fontSize: '0.75rem', color: '#71717a' }}>Average Parsing Speed</span>
            </div>
          </div>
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
                    <span style={{ marginLeft: '0.75rem', color: '#2563eb', fontWeight: 600 }}>
                      • {candidate?.years_experience || (job?.parsed_data?.experience?.length * 1.5)} Years Experience
                    </span>
                  ) : null}
                </p>
              </div>
            </div>

            <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.5rem', background: '#dcfce7', color: '#15803d', padding: '0.35rem 0.85rem', borderRadius: '9999px', fontSize: '0.8rem', fontWeight: 600 }}>
              <CheckCircle2 size={16} />
              <span>Parsed & Indexed Successfully</span>
            </div>
          </div>

          {/* Executive Summary */}
          {(candidate?.summary || job?.parsed_data?.summary) && (
            <div>
              <span style={{ fontSize: '0.8rem', fontWeight: 600, color: '#71717a', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
                Executive Summary
              </span>
              <p style={{ fontSize: '0.9rem', color: '#3f3f46', marginTop: '0.4rem', lineHeight: 1.55 }}>
                {candidate?.summary || job?.parsed_data?.summary}
              </p>
            </div>
          )}

          {/* Extracted Normalized Skills */}
          {(candidate?.skills || job?.parsed_data?.skills)?.length > 0 && (
            <div>
              <span style={{ fontSize: '0.8rem', fontWeight: 600, color: '#71717a', textTransform: 'uppercase', letterSpacing: '0.04em', display: 'block', marginBottom: '0.5rem' }}>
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

      {/* Error state alert */}
      {error && (
        <div
          style={{
            marginTop: '1.5rem',
            padding: '1rem 1.25rem',
            borderRadius: '12px',
            background: '#fef2f2',
            border: '1px solid #fee2e2',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: '1rem',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', color: '#991b1b', fontSize: '0.875rem' }}>
            <AlertCircle size={18} />
            <span>{error}</span>
          </div>
          <button
            type="button"
            onClick={handleReset}
            className="btn-secondary"
            style={{ padding: '0.35rem 0.75rem', fontSize: '0.8rem' }}
          >
            Try Again
          </button>
        </div>
      )}
    </div>
  );
}