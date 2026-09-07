import React, { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { useResumeUpload } from '../hooks/useResumeUpload';

export default function ResumeUploader() {
  const { upload, uploading, job, error } = useResumeUpload();
  const onDrop = useCallback(files => { if (files[0]) upload(files[0]); }, [upload]);
  const { getRootProps, getInputProps, isDragActive } = useDropzone({ onDrop, accept: { 'application/pdf': [], 'application/vnd.openxmlformats-officedocument.wordprocessingml.document': [], 'text/plain': [] }, maxFiles: 1 });
  return (
    <div className="uploader-wrapper">
      <div {...getRootProps()} className={dropzone }>
        <input {...getInputProps()} />
        <div className="dropzone-inner">
          <span className="dropzone-icon">↑</span>
          <p>{isDragActive ? 'Drop it!' : 'Drag & drop a resume here, or click to select'}</p>
          <small>PDF, DOCX or TXT — max 10 MB</small>
        </div>
      </div>
      {uploading && <p className="upload-status uploading">Uploading…</p>}
      {job && <p className="upload-status success">Queued! Job ID: {job.job_id}</p>}
      {error && <p className="upload-status error">{error}</p>}
    </div>
  );
}