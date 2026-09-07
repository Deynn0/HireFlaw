import React from 'react';

export default function SkillGap({ gaps }) {
  if (!gaps || gaps.length === 0) return <p className="no-gaps">No skill gaps detected!</p>;
  return (
    <div className="skill-gap">
      <h3>Skill Gaps</h3>
      <ul className="gap-list">
        {gaps.map((g, i) => (
          <li key={i} className="gap-item">
            <span className="gap-name">{g.canonical_name || g.skill_id}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}