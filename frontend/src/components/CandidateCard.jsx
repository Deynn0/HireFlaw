import React, { useMemo } from 'react';
import { Link } from 'react-router-dom';
import { MapPin, Mail, Briefcase, ChevronRight, Sparkles } from 'lucide-react';

export default function CandidateCard({ candidate, highlightSkills = [] }) {
  // Compute initials (e.g., Sarah Chen -> SC)
  const nameParts = (candidate.name || 'Candidate').trim().split(/\s+/);
  const initials = nameParts.length >= 2 
    ? `${nameParts[0][0]}${nameParts[nameParts.length - 1][0]}`.toUpperCase() 
    : (candidate.name?.[0] || 'C').toUpperCase();

  const skills = candidate.skills || [];
  const locationStr = candidate.location?.city
    ? `${candidate.location.city}${candidate.location.country ? `, ${candidate.location.country}` : ''}`
    : null;

  // Reorder skills so any selected filter skills appear first in the card preview
  const displaySkills = useMemo(() => {
    if (!skills || skills.length === 0) return [];
    if (!highlightSkills || highlightSkills.length === 0) return skills;

    const lowerHighlights = highlightSkills.map((s) => s.toLowerCase());
    return [...skills].sort((a, b) => {
      const nameA = (typeof a === 'string' ? a : a.name || a.canonical_name || '').toLowerCase();
      const nameB = (typeof b === 'string' ? b : b.name || b.canonical_name || '').toLowerCase();
      const aMatches = lowerHighlights.includes(nameA);
      const bMatches = lowerHighlights.includes(nameB);
      if (aMatches && !bMatches) return -1;
      if (!aMatches && bMatches) return 1;
      return 0;
    });
  }, [skills, highlightSkills]);

  return (
    <Link to={`/candidates/${candidate.id}`} className="talent-card-clerk">
      <div className="talent-card-top">
        <div className="talent-avatar-box">
          {initials}
        </div>
        <div className="talent-main-meta">
          <div className="talent-name-row">
            <h3 className="talent-name">{candidate.name}</h3>
            {candidate.is_sample && (
              <span className="talent-sample-badge" title="Preloaded sample candidate profile">
                <Sparkles size={11} /> Sample
              </span>
            )}
          </div>
          <p className="talent-role">{candidate.role || candidate.experience?.[0]?.title || 'Software Professional'}</p>
        </div>
      </div>

      {candidate.summary && (
        <p className="talent-summary-snippet">
          {candidate.summary}
        </p>
      )}

      <div className="talent-info-chips">
        <span className="talent-meta-item">
          <Mail size={13} />
          <span className="talent-meta-text">{candidate.email}</span>
        </span>
        {locationStr && (
          <span className="talent-meta-item">
            <MapPin size={13} />
            <span className="talent-meta-text">{locationStr}</span>
          </span>
        )}
        {candidate.years_experience !== undefined && candidate.years_experience !== null && (
          <span className="talent-meta-item talent-exp-pill">
            <Briefcase size={13} />
            <span>{candidate.years_experience} yrs exp</span>
          </span>
        )}
      </div>

      {displaySkills.length > 0 && (
        <div className="talent-skills-preview">
          {displaySkills.slice(0, 4).map((skill, idx) => {
            const skillName = typeof skill === 'string' ? skill : skill.name || skill.canonical_name;
            const isHighlighted = highlightSkills.some(
              (hs) => hs.toLowerCase() === (skillName || '').toLowerCase()
            );
            return (
              <span
                key={idx}
                className={`talent-skill-tag ${isHighlighted ? 'highlighted' : ''}`}
              >
                {skillName}
              </span>
            );
          })}
          {displaySkills.length > 4 && (
            <span className="talent-skill-tag more">
              +{displaySkills.length - 4} more
            </span>
          )}
        </div>
      )}

      <div className="talent-card-footer">
        <span className="talent-view-link">
          View Profile <ChevronRight size={15} />
        </span>
      </div>
    </Link>
  );
}