import React from 'react';
import { Link } from 'react-router-dom';
import { MapPin, Mail, Briefcase, ChevronRight, Sparkles } from 'lucide-react';

export default function CandidateCard({ candidate }) {
  // Compute initials (e.g., Sarah Chen -> SC)
  const nameParts = (candidate.name || 'Candidate').trim().split(/\s+/);
  const initials = nameParts.length >= 2 
    ? `${nameParts[0][0]}${nameParts[nameParts.length - 1][0]}`.toUpperCase() 
    : (candidate.name?.[0] || 'C').toUpperCase();

  const skills = candidate.skills || [];
  const locationStr = candidate.location?.city
    ? `${candidate.location.city}${candidate.location.country ? `, ${candidate.location.country}` : ''}`
    : null;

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

      {skills.length > 0 && (
        <div className="talent-skills-preview">
          {skills.slice(0, 4).map((skill, idx) => (
            <span key={idx} className="talent-skill-tag">
              {typeof skill === 'string' ? skill : skill.name || skill.canonical_name}
            </span>
          ))}
          {skills.length > 4 && (
            <span className="talent-skill-tag more">
              +{skills.length - 4} more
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