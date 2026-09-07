import React, { useEffect, useState } from 'react';
import CandidateCard from '../components/CandidateCard';
import { listCandidates } from '../services/candidateApi';

export default function Candidates() {
  const [candidates, setCandidates] = useState([]);
  useEffect(() => {
    listCandidates().then(r => setCandidates(r.data.items || [])).catch(() => {});
  }, []);
  return (
    <div className="page">
      <h1 className="page-title">Candidates</h1>
      <div className="candidates-grid">
        {candidates.map(c => <CandidateCard key={c.id} candidate={c} />)}
        {candidates.length === 0 && <p className="empty-state">No candidates yet. Upload a resume to get started.</p>}
      </div>
    </div>
  );
}