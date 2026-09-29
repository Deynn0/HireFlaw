import React from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  ArrowLeft,
  Target,
  Mail,
  Phone,
  MapPin,
  Briefcase,
  GraduationCap,
  Sparkles,
  Layers,
  Calendar,
  Upload,
} from 'lucide-react';
import { useCandidate } from '../hooks/useCandidate';
import Loading from '../components/Loading';
import ResumeValidationReport from '../components/ResumeValidationReport';

export default function CandidateDetails() {
  const { id } = useParams();
  const { candidate, loading, error } = useCandidate(id);

  if (loading) {
    return (
      <div className="talent-page-container talent-loading-state">
        <Loading />
      </div>
    );
  }

  if (error || !candidate) {
    return (
      <div className="talent-page-container">
        <div className="talent-empty-state">
          <h3>Candidate Profile Not Found</h3>
          <p>We couldn't retrieve profile details for this candidate ID.</p>
          <Link to="/candidates" className="btn-clerk-primary" style={{ marginTop: '1rem' }}>
            <ArrowLeft size={16} /> Back to Candidates
          </Link>
        </div>
      </div>
    );
  }

  const skills = candidate.skills || [];
  const experience = candidate.experience || candidate.experiences || [];
  const education = candidate.education || candidate.educations || [];

  // Compute initials
  const nameParts = (candidate.name || 'Candidate').trim().split(/\s+/);
  const initials = nameParts.length >= 2
    ? `${nameParts[0][0]}${nameParts[nameParts.length - 1][0]}`.toUpperCase()
    : (candidate.name?.[0] || 'C').toUpperCase();

  const locationStr = candidate.location?.city
    ? `${candidate.location.city}${candidate.location.country ? `, ${candidate.location.country}` : ''}`
    : null;

  return (
    <div className="talent-page-container">
      {/* ── Top Navigation Bar ──────────────────────────────────── */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.75rem', flexWrap: 'wrap', gap: '1rem' }}>
        <Link to="/candidates" className="btn-clerk-secondary">
          <ArrowLeft size={16} /> All Candidates
        </Link>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
          <Link to="/upload" className="btn-clerk-primary">
            <Upload size={15} /> Upload Resume
          </Link>
          <Link to={`/matching?candidateId=${candidate.id}`} className="btn-clerk-primary">
            <Target size={16} /> Match With Jobs
          </Link>
        </div>
      </div>

      {/* ── Main Profile Header Card ────────────────────────────── */}
      <div className="candidate-profile-card" style={{ borderRadius: 20, padding: '2.25rem', marginBottom: '1.75rem' }}>
        <div style={{ display: 'flex', alignItems: 'flex-start', gap: '1.5rem', flexWrap: 'wrap' }}>
          <div className="talent-avatar-box" style={{ width: 64, height: 64, fontSize: '1.5rem', borderRadius: 16 }}>
            {initials}
          </div>
          <div style={{ flex: 1, minWidth: 260 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', flexWrap: 'wrap' }}>
              <h1 className="talent-page-title" style={{ margin: 0 }}>
                {candidate.name}
              </h1>
              {candidate.is_sample && (
                <span className="talent-sample-badge">
                  <Sparkles size={11} /> Sample Profile
                </span>
              )}
            </div>

            <p style={{ fontSize: '1.05rem', fontWeight: 600, color: '#3f3f46', marginTop: '0.25rem', marginBottom: '0.65rem' }}>
              {candidate.role || candidate.experience?.[0]?.title || 'Professional Candidate'}
            </p>

            <div style={{ display: 'flex', alignItems: 'center', gap: '1.25rem', flexWrap: 'wrap', color: '#71717a', fontSize: '0.85rem' }}>
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}>
                <Mail size={14} /> {candidate.email}
              </span>
              {candidate.phone && (
                <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}>
                  <Phone size={14} /> {candidate.phone}
                </span>
              )}
              {locationStr && (
                <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}>
                  <MapPin size={14} /> {locationStr}
                </span>
              )}
              {candidate.years_experience !== undefined && candidate.years_experience !== null && (
                <span className="talent-exp-pill">
                  <Briefcase size={13} /> {candidate.years_experience} years experience
                </span>
              )}
            </div>
          </div>
        </div>

        {candidate.summary && (
          <div style={{ marginTop: '1.5rem', paddingTop: '1.5rem', borderTop: '1px solid rgba(19, 19, 22, 0.06)' }}>
            <h3 style={{ fontSize: '0.875rem', fontWeight: 700, color: '#131316', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '0.5rem' }}>
              Executive Summary
            </h3>
            <p style={{ color: '#52525b', lineHeight: 1.65, fontSize: '0.925rem' }}>
              {candidate.summary}
            </p>
          </div>
        )}
      </div>

      {/* ── Resume Quality & ATS Validation Report ─────────────── */}
      {candidate.validation && (
        <div style={{ marginBottom: '1.75rem' }}>
          <ResumeValidationReport validation={candidate.validation} />
        </div>
      )}

      {/* ── Extracted Skills Showcase ───────────────────────────── */}
      {skills.length > 0 && (
        <div style={{ background: '#ffffff', border: '1px solid rgba(19, 19, 22, 0.08)', borderRadius: 20, padding: '1.75rem', boxShadow: '0 4px 16px rgba(0,0,0,0.02)', marginBottom: '1.75rem' }}>
          <h3 style={{ fontSize: '1rem', fontWeight: 700, color: '#131316', marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Layers size={18} color="#2563eb" /> Extracted Skills & Competencies ({skills.length})
          </h3>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
            {skills.map((skill, idx) => (
              <span key={idx} className="resume-skill-chip primary" style={{ fontSize: '0.85rem', padding: '0.4rem 0.85rem' }}>
                {typeof skill === 'string' ? skill : skill.name || skill.canonical_name || 'Skill'}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* ── Work Experience Timeline ────────────────────────────── */}
      {experience.length > 0 && (
        <div style={{ background: '#ffffff', border: '1px solid rgba(19, 19, 22, 0.08)', borderRadius: 20, padding: '1.75rem', boxShadow: '0 4px 16px rgba(0,0,0,0.02)', marginBottom: '1.75rem' }}>
          <h3 style={{ fontSize: '1rem', fontWeight: 700, color: '#131316', marginBottom: '1.25rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Briefcase size={18} color="#131316" /> Work Experience
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
            {experience.map((exp, idx) => (
              <div key={idx} style={{ borderLeft: '2px solid #131316', paddingLeft: '1.25rem', position: 'relative' }}>
                <div style={{ position: 'absolute', left: -5, top: 4, width: 8, height: 8, borderRadius: '50%', background: '#131316' }} />
                <h4 style={{ fontSize: '1rem', fontWeight: 700, color: '#131316', margin: 0 }}>
                  {exp.title} <span style={{ color: '#71717a', fontWeight: 500 }}>at {exp.company}</span>
                </h4>
                <p style={{ fontSize: '0.8rem', color: '#a1a1aa', margin: '0.25rem 0 0.5rem', display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                  <Calendar size={13} /> {exp.start_date} – {exp.end_date || 'Present'}
                </p>
                {exp.description && (
                  <p style={{ fontSize: '0.875rem', color: '#52525b', lineHeight: 1.55 }}>
                    {exp.description}
                  </p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* ── Education Credentials ───────────────────────────────── */}
      {education.length > 0 && (
        <div style={{ background: '#ffffff', border: '1px solid rgba(19, 19, 22, 0.08)', borderRadius: 20, padding: '1.75rem', boxShadow: '0 4px 16px rgba(0,0,0,0.02)' }}>
          <h3 style={{ fontSize: '1rem', fontWeight: 700, color: '#131316', marginBottom: '1.25rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <GraduationCap size={18} color="#16a34a" /> Education & Credentials
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
            {education.map((edu, idx) => (
              <div key={idx} style={{ borderLeft: '2px solid #16a34a', paddingLeft: '1.25rem', position: 'relative' }}>
                <div style={{ position: 'absolute', left: -5, top: 4, width: 8, height: 8, borderRadius: '50%', background: '#16a34a' }} />
                <h4 style={{ fontSize: '0.975rem', fontWeight: 700, color: '#131316', margin: 0 }}>
                  {edu.degree} in {edu.field}
                </h4>
                <p style={{ fontSize: '0.825rem', color: '#71717a', marginTop: '0.2rem' }}>
                  {edu.institution} {edu.start_year || edu.end_year ? `(${edu.start_year || ''} – ${edu.end_year || ''})` : ''}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}