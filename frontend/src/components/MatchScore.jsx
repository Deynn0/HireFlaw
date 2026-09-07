import React from 'react';

export default function MatchScore({ score, label }) {
  const pct = Math.round((score || 0) * 100);
  return (
    <div className="match-score">
      <div className="score-ring" style={{'--pct': pct}}>
        <span className="score-value">{pct}%</span>
      </div>
      {label && <p className="score-label">{label}</p>}
    </div>
  );
}