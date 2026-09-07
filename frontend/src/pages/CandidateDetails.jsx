import React from 'react';
import { useParams } from 'react-router-dom';
import { useCandidate } from '../hooks/useCandidate';
import SkillBadge from '../components/SkillBadge';
import Loading from '../components/Loading';

export default function CandidateDetails() {
  const { id } = useParams();
  const { candidate, loading } = useCandidate(id);
  if (loading) return <Loading />;
  if (!candidate) return <p>Candidate not found.</p>;
  return (
    <div className="page">
      <h1 className="page-title">{candidate.name}</h1>
      <p>{candidate.email}</p>
    </div>
  );
}