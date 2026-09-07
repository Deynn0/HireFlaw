import React from 'react';

export default function Dashboard() {
  return (
    <div className="page">
      <h1 className="page-title">Dashboard</h1>
      <div className="stats-grid">
        <div className="stat-card"><span className="stat-value">0</span><span className="stat-label">Candidates</span></div>
        <div className="stat-card"><span className="stat-value">0</span><span className="stat-label">Resumes Parsed</span></div>
        <div className="stat-card"><span className="stat-value">0</span><span className="stat-label">Jobs</span></div>
        <div className="stat-card"><span className="stat-value">0</span><span className="stat-label">Matches</span></div>
      </div>
    </div>
  );
}