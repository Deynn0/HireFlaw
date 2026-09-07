import React from 'react';
import MatchScore from '../components/MatchScore';
import SkillGap from '../components/SkillGap';

export default function JobMatching() {
  return (
    <div className="page">
      <h1 className="page-title">Job Matching</h1>
      <p className="empty-state">Select a candidate and job to see match results.</p>
    </div>
  );
}