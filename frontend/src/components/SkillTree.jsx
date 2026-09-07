import React, { useState } from 'react';

export default function SkillTree({ skills }) {
  const byCategory = skills.reduce((acc, s) => {
    const cat = s.category || 'Other';
    (acc[cat] = acc[cat] || []).push(s);
    return acc;
  }, {});
  return (
    <div className="skill-tree">
      {Object.entries(byCategory).map(([cat, items]) => (
        <details key={cat} className="skill-category" open>
          <summary className="skill-category-name">{cat} <span className="count">({items.length})</span></summary>
          <div className="skill-list">{items.map(s => <span key={s.id} className="skill-node">{s.name}</span>)}</div>
        </details>
      ))}
      {skills.length === 0 && <p className="empty-state">No skills in taxonomy yet.</p>}
    </div>
  );
}