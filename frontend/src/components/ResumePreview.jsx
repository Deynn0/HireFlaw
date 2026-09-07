import React from 'react';

export default function ResumePreview({ parsed }) {
  if (!parsed) return null;
  return (
    <div className="resume-preview">
      <h2>{parsed.name}</h2>
      <p>{parsed.email} {parsed.phone ? `· ${parsed.phone}` : ''}</p>
      {parsed.summary && <p className="summary">{parsed.summary}</p>}
    </div>
  );
}