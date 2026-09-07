import React from 'react';
import { Link } from 'react-router-dom';

export default function CandidateCard({ candidate }) {
  return (
    <Link to={`/candidates/${candidate.id}`} className="candidate-card">
      <div className="avatar">{candidate.name?.[0] ?? '?'}</div>
      <div className="card-info">
        <h3>{candidate.name}</h3>
        <p>{candidate.email}</p>
        {candidate.years_experience && <span className="exp-badge">{candidate.years_experience}y exp</span>}
      </div>
    </Link>
  );
}