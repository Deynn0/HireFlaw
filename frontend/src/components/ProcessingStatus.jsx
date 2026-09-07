import React from 'react';

const statusColors = { queued: '#eab308', processing: '#3b82f6', completed: '#22c55e', failed: '#ef4444' };

export default function ProcessingStatus({ jobs }) {
  if (!jobs?.length) return <p className="empty-state">No processing jobs.</p>;
  return (
    <ul className="job-list">
      {jobs.map(j => (
        <li key={j.id} className="job-item">
          <span className="job-id">{j.id.slice(0, 8)}…</span>
          <span className="job-status" style={{ color: statusColors[j.status] }}>{j.status}</span>
        </li>
      ))}
    </ul>
  );
}