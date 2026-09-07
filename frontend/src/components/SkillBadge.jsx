import React from 'react';

const levelColors = { 1: '#ef4444', 2: '#f97316', 3: '#eab308', 4: '#22c55e', 5: '#3b82f6' };

export default function SkillBadge({ skill }) {
  const color = levelColors[skill.proficiency] || '#6b7280';
  return (
    <span className="skill-badge" style={{ borderColor: color }}>
      {skill.canonical_name || skill.name}
      {skill.proficiency && <span className="skill-level" style={{ background: color }}>{skill.proficiency}</span>}
    </span>
  );
}