import React from 'react';
import ResumeUploader from '../components/ResumeUploader';

export default function UploadResume() {
  return (
    <div
      className="page"
      style={{
        width: '100%',
        maxWidth: '1080px',
        margin: '0 auto',
        padding: '2rem 1.5rem 5rem 1.5rem',
      }}
    >
      <ResumeUploader />
    </div>
  );
}