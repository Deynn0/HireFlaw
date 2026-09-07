import React from 'react';
import { useParams, Link } from 'react-router-dom';
import { useCandidate } from '../hooks/useCandidate';
import Loading from '../components/Loading';

export default function CandidateDetails() {
  const { id } = useParams();
  const { candidate, loading, error } = useCandidate(id);

  if (loading) return <Loading />;
  if (error || !candidate) {
    return (
      <div className="page">
        <p className="upload-status error">Candidate not found or error loading profile.</p>
        <Link to="/candidates" className="btn btn-outline" style={{ marginTop: '1rem' }}>
          ← Back to Candidates
        </Link>
      </div>
    );
  }

  const skills = candidate.skills || [];
  const experience = candidate.experience || [];
  const education = candidate.education || [];

  return (
    <div className="page">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem', flexWrap: 'wrap', gap: '1rem' }}>
        <Link to="/candidates" className="btn btn-outline" style={{ padding: '0.4rem 0.8rem', fontSize: '0.85rem' }}>
          ← All Candidates
        </Link>
        <Link to={`/matching?candidateId=${candidate.id}`} className="btn btn-primary">
          Match With Jobs →
        </Link>
      </div>

      <div style={{ background: 'var(--bg-surface)', border: '1px solid var(--border)', borderRadius: 'var(--radius)', padding: '2rem', marginBottom: '1.5rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1.25rem', marginBottom: '1.25rem' }}>
          <div className="avatar" style={{ width: 56, height: 56, fontSize: '1.4rem' }}>
            {(candidate.name || 'C')[0]}
          </div>
          <div>
            <h1 className="page-title" style={{ margin: 0, fontSize: '1.6rem' }}>{candidate.name}</h1>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginTop: '0.2rem' }}>
              {candidate.email}
              {candidate.phone && ` · ${candidate.phone}`}
              {candidate.location?.city && ` · ${candidate.location.city}${candidate.location.country ? `, ${candidate.location.country}` : ''}`}
            </p>
            {candidate.years_experience && (
              <span className="exp-badge" style={{ marginTop: '0.4rem' }}>
                {candidate.years_experience} years experience
              </span>
            )}
          </div>
        </div>

        {candidate.summary && (
          <div style={{ marginTop: '1.25rem', paddingTop: '1.25rem', borderTop: '1px solid var(--border)' }}>
            <h3 style={{ fontSize: '0.95rem', fontWeight: 600, marginBottom: '0.5rem' }}>Professional Summary</h3>
            <p style={{ color: 'var(--text-secondary)', lineHeight: 1.6, fontSize: '0.9rem' }}>
              {candidate.summary}
            </p>
          </div>
        )}
      </div>

      {skills.length > 0 && (
        <div style={{ background: 'var(--bg-surface)', border: '1px solid var(--border)', borderRadius: 'var(--radius)', padding: '1.5rem', marginBottom: '1.5rem' }}>
          <h3 style={{ fontSize: '1.05rem', fontWeight: 600, marginBottom: '1rem' }}>Extracted Skills ({skills.length})</h3>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
            {skills.map((skill, idx) => (
              <span key={idx} className="skill-badge" style={{ borderColor: 'var(--accent)', color: 'var(--accent)', padding: '0.35rem 0.75rem', fontSize: '0.85rem' }}>
                {typeof skill === 'string' ? skill : skill.name || skill.canonical_name || 'Skill'}
              </span>
            ))}
          </div>
        </div>
      )}

      {experience.length > 0 && (
        <div style={{ background: 'var(--bg-surface)', border: '1px solid var(--border)', borderRadius: 'var(--radius)', padding: '1.5rem', marginBottom: '1.5rem' }}>
          <h3 style={{ fontSize: '1.05rem', fontWeight: 600, marginBottom: '1rem' }}>Work Experience</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
            {experience.map((exp, idx) => (
              <div key={idx} style={{ borderLeft: '2px solid var(--accent)', paddingLeft: '1rem' }}>
                <h4 style={{ fontSize: '0.95rem', fontWeight: 600 }}>{exp.title} <span style={{ color: 'var(--text-secondary)', fontWeight: 400 }}>at {exp.company}</span></h4>
                <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '0.4rem' }}>
                  {exp.start_date} – {exp.end_date || 'Present'}
                </p>
                {exp.description && (
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-primary)', lineHeight: 1.5 }}>
                    {exp.description}
                  </p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {education.length > 0 && (
        <div style={{ background: 'var(--bg-surface)', border: '1px solid var(--border)', borderRadius: 'var(--radius)', padding: '1.5rem' }}>
          <h3 style={{ fontSize: '1.05rem', fontWeight: 600, marginBottom: '1rem' }}>Education</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {education.map((edu, idx) => (
              <div key={idx} style={{ borderLeft: '2px solid var(--success)', paddingLeft: '1rem' }}>
                <h4 style={{ fontSize: '0.95rem', fontWeight: 600 }}>{edu.degree} in {edu.field}</h4>
                <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                  {edu.institution} ({edu.start_year || ''} – {edu.end_year || ''})
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}