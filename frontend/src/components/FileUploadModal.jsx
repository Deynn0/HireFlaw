import React, { useState, useEffect, useRef, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Settings, X, UploadCloud, HelpCircle } from 'lucide-react';

/**
 * Custom PDF Badge SVG Icon matching the exact reference design
 */
export function PdfFileBadge({ className = '' }) {
  return (
    <div className={`upload-pdf-icon-badge ${className}`} aria-label="PDF Document">
      <svg
        width="34"
        height="40"
        viewBox="0 0 34 40"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
      >
        {/* Document Outline with folded corner */}
        <path
          d="M3 6C3 4.34315 4.34315 3 6 3H22L31 12V34C31 35.6569 29.6569 37 28 37H6C4.34315 37 3 35.6569 3 34V6Z"
          fill="#FFFFFF"
          stroke="#D1D5DB"
          strokeWidth="1.5"
          strokeLinejoin="round"
        />
        {/* Folded corner flap */}
        <path
          d="M22 3V12H31"
          stroke="#D1D5DB"
          strokeWidth="1.5"
          strokeLinejoin="round"
        />
        {/* Red PDF Pill Badge */}
        <rect x="1.5" y="22" width="22" height="12" rx="3" fill="#DC2626" />
        <text
          x="12.5"
          y="30.5"
          fill="#FFFFFF"
          fontSize="7"
          fontWeight="800"
          fontFamily="system-ui, -apple-system, sans-serif"
          textAnchor="middle"
          letterSpacing="0.5px"
        >
          PDF
        </text>
      </svg>
    </div>
  );
}

/**
 * FileUploadModal Component
 * 
 * Adapts reference image layout to the project's Clerk-inspired design system.
 * 
 * @param {boolean} isOpen - Controls modal visibility
 * @param {function} onClose - Triggered on modal dismiss (X, ESC, backdrop)
 * @param {function} onUpload - Callback when file is uploaded (file, progress)
 * @param {function} onUrlImport - Callback when a URL is submitted
 * @param {boolean} isModal - If false, renders as an inline component
 * @param {object} initialFile - Optional preset file object for demo/progress state
 */
export default function FileUploadModal({
  isOpen = true,
  onClose = () => {},
  onUpload,
  onUrlImport,
  isModal = true,
  initialFile = {
    name: 'my-cv.pdf',
    sizeBytes: 122880, // 120 KB
    uploadedBytes: 0,
    progress: 20,
    status: 'uploading', // 'uploading' | 'completed' | 'error'
    type: 'pdf',
  },
  acceptedFormatsText = 'JPEG, PNG, PDF, and MP4 formats, up to 50 MB.',
  maxSizeMB = 50,
}) {
  const [fileItem, setFileItem] = useState(initialFile);
  const [urlInput, setUrlInput] = useState('');
  const [showTooltip, setShowTooltip] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [autoParse, setAutoParse] = useState(true);
  const modalRef = useRef(null);
  const fileInputRef = useRef(null);

  // Close on Escape key press
  useEffect(() => {
    if (!isOpen || !isModal) return;
    const handleKeyDown = (e) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, isModal, onClose]);

  // Simulated progress increment for demonstration if active
  useEffect(() => {
    if (!fileItem || fileItem.status !== 'uploading' || fileItem.progress >= 100) return;

    const timer = setInterval(() => {
      setFileItem((prev) => {
        if (!prev || prev.status !== 'uploading') return prev;
        const nextProgress = Math.min(prev.progress + 15, 100);
        const nextUploadedBytes = Math.round((nextProgress / 100) * prev.sizeBytes);
        return {
          ...prev,
          progress: nextProgress,
          uploadedBytes: nextUploadedBytes,
          status: nextProgress === 100 ? 'completed' : 'uploading',
        };
      });
    }, 900);

    return () => clearInterval(timer);
  }, [fileItem?.status, fileItem?.progress]);

  // Handle local file selection
  const handleProcessFile = useCallback((file) => {
    if (!file) return;

    const newFileItem = {
      name: file.name,
      sizeBytes: file.size,
      uploadedBytes: 0,
      progress: 10,
      status: 'uploading',
      type: file.name.split('.').pop()?.toLowerCase() || 'file',
      rawFile: file,
    };

    setFileItem(newFileItem);

    if (onUpload) {
      onUpload(file);
    }
  }, [onUpload]);

  // react-dropzone integration
  const onDrop = useCallback(
    (acceptedFiles) => {
      if (acceptedFiles && acceptedFiles.length > 0) {
        handleProcessFile(acceptedFiles[0]);
      }
    },
    [handleProcessFile]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    maxSize: maxSizeMB * 1024 * 1024,
    multiple: false,
    noClick: false,
  });

  const handleRemoveFile = (e) => {
    e?.stopPropagation();
    setFileItem(null);
  };

  const handleUrlSubmit = (e) => {
    e.preventDefault();
    if (!urlInput.trim()) return;

    if (onUrlImport) {
      onUrlImport(urlInput.trim());
    } else {
      // Simulate file import from URL
      const inferredName = urlInput.split('/').pop() || 'remote-document.pdf';
      setFileItem({
        name: inferredName,
        sizeBytes: 245760, // 240 KB
        uploadedBytes: 40960,
        progress: 25,
        status: 'uploading',
        type: inferredName.split('.').pop()?.toLowerCase() || 'pdf',
      });
    }
    setUrlInput('');
  };

  if (!isOpen) return null;

  const formatSize = (bytes) => {
    if (!bytes || bytes === 0) return '0 KB';
    if (bytes < 1024 * 1024) {
      return `${Math.round(bytes / 1024)} KB`;
    }
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  const modalContent = (
    <div
      className="upload-modal-container"
      ref={modalRef}
      role="dialog"
      aria-modal={isModal}
      aria-labelledby="upload-modal-title"
      onClick={(e) => e.stopPropagation()}
    >
      {/* ── Header Section ──────────────────────────────────── */}
      <header className="upload-modal-header">
        <div className="upload-modal-header-left">
          <button
            type="button"
            className="upload-settings-btn"
            title="Upload Settings"
            aria-label="Upload Settings"
            onClick={() => setShowSettings(!showSettings)}
          >
            <Settings size={18} strokeWidth={1.8} />
          </button>
          <div className="upload-header-titles">
            <h2 id="upload-modal-title" className="upload-header-title">
              Upload files
            </h2>
            <p className="upload-header-subtitle">
              Select and upload the files of your choice
            </p>
          </div>
        </div>

        <button
          type="button"
          className="upload-close-btn"
          aria-label="Close modal"
          title="Close"
          onClick={onClose}
        >
          <X size={18} strokeWidth={2} />
        </button>
      </header>

      {/* Settings popover preview if toggled */}
      {showSettings && (
        <div
          style={{
            padding: '0.85rem 1.6rem',
            background: 'var(--bg-subtle)',
            borderBottom: '1px solid var(--border-subtle)',
            fontSize: '0.8125rem',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
          }}
        >
          <span style={{ color: 'var(--text-secondary)' }}>
            Auto-extract text & candidate skills on complete
          </span>
          <input
            type="checkbox"
            checked={autoParse}
            onChange={(e) => setAutoParse(e.target.checked)}
            style={{ cursor: 'pointer' }}
          />
        </div>
      )}

      {/* ── Modal Body ──────────────────────────────────────── */}
      <div className="upload-modal-body">
        {/* Drag & Drop Area */}
        <div
          {...getRootProps()}
          className={`upload-dropzone ${isDragActive ? 'drag-active' : ''}`}
        >
          <input {...getInputProps()} ref={fileInputRef} />
          
          <div className="upload-cloud-icon-wrap">
            <UploadCloud size={38} strokeWidth={1.75} />
          </div>

          <h3 className="upload-dropzone-heading">
            Choose a file or drag & drop it here.
          </h3>

          <p className="upload-dropzone-help">
            {acceptedFormatsText}
          </p>

          <button
            type="button"
            className="upload-browse-btn"
            onClick={(e) => {
              e.stopPropagation();
              if (fileInputRef.current) fileInputRef.current.click();
            }}
          >
            Browse File
          </button>
        </div>

        {/* File Progress Item */}
        {fileItem && (
          <div className="upload-file-card" role="region" aria-label="Upload Progress">
            <div className="upload-file-row">
              <div className="upload-file-info-group">
                {/* PDF Badge Icon */}
                <PdfFileBadge />

                <div className="upload-file-text-meta">
                  <span className="upload-file-name" title={fileItem.name}>
                    {fileItem.name}
                  </span>
                  <div className="upload-file-submeta">
                    <span>
                      {formatSize(fileItem.uploadedBytes)} of {formatSize(fileItem.sizeBytes)}
                    </span>
                    <span>•</span>
                    {fileItem.status === 'uploading' && (
                      <>
                        <span className="upload-spin-glyph">✱</span>
                        <span>Uploading...</span>
                      </>
                    )}
                    {fileItem.status === 'completed' && (
                      <span style={{ color: 'var(--success)', fontWeight: 500 }}>
                        Completed
                      </span>
                    )}
                  </div>
                </div>
              </div>

              <button
                type="button"
                className="upload-file-remove-btn"
                aria-label="Remove or cancel file"
                title="Remove file"
                onClick={handleRemoveFile}
              >
                <X size={15} strokeWidth={2} />
              </button>
            </div>

            {/* Progress bar */}
            <div className="upload-progress-container">
              <div
                className="upload-progress-bar-fill"
                style={{ width: `${fileItem.progress}%` }}
                role="progressbar"
                aria-valuenow={fileItem.progress}
                aria-valuemin="0"
                aria-valuemax="100"
              />
            </div>
          </div>
        )}

        {/* Separator */}
        <div className="upload-divider-row">
          <div className="upload-divider-line" />
          <span className="upload-divider-badge">OR</span>
        </div>

        {/* URL Import Section */}
        <form onSubmit={handleUrlSubmit} className="upload-url-section">
          <label htmlFor="url-import-input" className="upload-url-label">
            Import from URL Link
          </label>

          <div className="upload-url-input-container">
            <span className="upload-url-prefix">http://</span>
            <input
              id="url-import-input"
              type="text"
              className="upload-url-input"
              placeholder="Paste file URL"
              value={urlInput}
              onChange={(e) => setUrlInput(e.target.value)}
              aria-label="Paste file URL"
            />
            <button
              type="button"
              className="upload-url-info-btn"
              aria-label="URL import information"
              title="URL Information"
              onMouseEnter={() => setShowTooltip(true)}
              onMouseLeave={() => setShowTooltip(false)}
              onClick={() => setShowTooltip((prev) => !prev)}
            >
              <HelpCircle size={17} strokeWidth={1.75} />
            </button>
          </div>

          {/* Info Tooltip */}
          {showTooltip && (
            <div className="upload-info-tooltip" role="tooltip">
              Direct links to PDF, PNG, JPG, or cloud file storage
            </div>
          )}
        </form>
      </div>
    </div>
  );

  if (!isModal) {
    return modalContent;
  }

  return (
    <div
      className="upload-modal-backdrop"
      onClick={onClose}
      aria-hidden="false"
    >
      {modalContent}
    </div>
  );
}
