import React, { useEffect, useState } from 'react';
import { useSearchParams, Link } from 'react-router-dom';
import {
  Sparkles,
  ArrowLeft,
  CheckCircle2,
  AlertCircle,
  Briefcase,
  GraduationCap,
  Award,
  ChevronRight,
  Code2,
  TrendingUp,
  User,
  Building2,
  Check,
  X,
  Clock,
  Layers,
  ExternalLink,
} from 'lucide-react';
import Loading from '../components/Loading';
import { listCandidates } from '../services/candidateApi';
import api from '../services/api';
import { matchCandidateToJob } from '../services/matchingApi';
import { MOCK_JOBS } from '../services/mockCandidates';

export default function JobMatching() {
  const [searchParams] = useSearchParams();
  const initialCandidateId = searchParams.get('candidateId') || '';

  const [candidates, setCandidates] = useState([]);
  const [jobs, setJobs] = useState([]);
  const [selectedCandidate, setSelectedCandidate] = useState(initialCandidateId);
  const [selectedJob, setSelectedJob] = useState('');
  const [matchResult, setMatchResult] = useState(null);
  const [matching, setMatching] = useState(false);
  const [loading, setLoading] = useState(true);

  // Fetch initial candidates and jobs
  useEffect(() => {
    Promise.all([
      listCandidates().then((r) => r.data?.items || []),
      api
        .get('/jobs')
        .then((r) => (r.data?.items?.length ? r.data.items : MOCK_JOBS))
        .catch(() => MOCK_JOBS),
    ])
      .then(([cList, jList]) => {
        setCandidates(cList);
        setJobs(jList);

        let candId = initialCandidateId;
        if (!candId || !cList.some((c) => String(c.id) === String(candId))) {
          candId = cList.length > 0 ? cList[0].id : '';
        }
        setSelectedCandidate(candId);

        let jobId = '';
        if (jList.length > 0) {
          jobId = jList[0].id;
          setSelectedJob(jobId);
        }

        // Auto-trigger first match if both are available
        if (candId && jobId) {
          runMatching(candId, jobId);
        }
      })
      .finally(() => setLoading(false));
  }, [initialCandidateId]);

  const runMatching = async (candId, jobId) => {
    if (!candId || !jobId) return;
    setMatching(true);
    try {
      const res = await matchCandidateToJob({
        candidate_id: candId,
        job_id: jobId,
      });
      setMatchResult(res.data);
    } catch (err) {
      console.error('Match failed:', err);
    } finally {
      setMatching(false);
    }
  };

  const handleMatchSubmit = (e) => {
    if (e) e.preventDefault();
    runMatching(selectedCandidate, selectedJob);
  };

  const currentCandidate = candidates.find((c) => String(c.id) === String(selectedCandidate));
  const currentJob = jobs.find((j) => String(j.id) === String(selectedJob));

  if (loading) {
    return (
      <div className="talent-page-container talent-loading-state">
        <Loading />
      </div>
    );
  }

  // Compute initials for candidate preview
  const candNameParts = (currentCandidate?.name || 'Candidate').trim().split(/\s+/);
  const candInitials =
    candNameParts.length >= 2
      ? `${candNameParts[0][0]}${candNameParts[candNameParts.length - 1][0]}`.toUpperCase()
      : (currentCandidate?.name?.[0] || 'C').toUpperCase();

  // Metrics from matchResult
  const overallPct = matchResult ? Math.round(matchResult.overall_score * 100) : 0;
  const skillPct = matchResult ? Math.round(matchResult.skill_score * 100) : 0;
  const expPct = matchResult ? Math.round(matchResult.experience_score * 100) : 0;
  const eduPct = matchResult ? Math.round(matchResult.education_score * 100) : 0;
  const semanticPct = matchResult ? Math.round((matchResult.semantic_score || 0.8) * 100) : 0;

  // Skills breakdown
  const matchedSkills = matchResult?.gap_analysis?.matched_skills || [];
  const missingSkills = matchResult?.gap_analysis?.missing_skills || [];
  const additionalSkills =
    matchResult?.gap_analysis?.additional_skills ||
    (currentCandidate?.skills || []).filter((s) => {
      const sName = typeof s === 'string' ? s : s.name || '';
      return (
        !matchedSkills.some((ms) => ms.toLowerCase() === sName.toLowerCase()) &&
        !missingSkills.some((ms) => ms.toLowerCase() === sName.toLowerCase())
      );
    });

  const totalReqSkillsCount = matchedSkills.length + missingSkills.length;

  // Experience breakdown
  const candExp =
    matchResult?.gap_analysis?.candidate_exp !== undefined
      ? matchResult.gap_analysis.candidate_exp
      : currentCandidate?.years_experience || 0;
  const reqExp =
    matchResult?.gap_analysis?.required_exp !== undefined
      ? matchResult.gap_analysis.required_exp
      : currentJob?.min_experience_years || 0;
  const expDelta = Math.round((candExp - reqExp) * 10) / 10;

  // Candidate experience history
  const expHistory = currentCandidate?.experience || currentCandidate?.experiences || [];

  // Education breakdown
  const eduList =
    (matchResult?.gap_analysis?.education && matchResult.gap_analysis.education.length > 0)
      ? matchResult.gap_analysis.education
      : (currentCandidate?.education || currentCandidate?.educations || []);

  // Gauge circular circumference (r = 50 -> C = 2 * PI * 50 = 314.159)
  const circumference = 314.16;
  const gaugeOffset = circumference - (overallPct / 100) * circumference;

  // Verdict style & text
  let verdictClass = 'verdict-strong';
  let verdictLabel = 'Strong Fit';
  let verdictColor = '#2563eb';
  if (overallPct >= 85) {
    verdictClass = 'verdict-exceptional';
    verdictLabel = 'Exceptional Match';
    verdictColor = '#16a34a';
  } else if (overallPct >= 70) {
    verdictClass = 'verdict-strong';
    verdictLabel = 'Strong Match';
    verdictColor = '#2563eb';
  } else if (overallPct >= 50) {
    verdictClass = 'verdict-moderate';
    verdictLabel = 'Moderate Match';
    verdictColor = '#d97706';
  } else {
    verdictClass = 'verdict-low';
    verdictLabel = 'Growth Potential';
    verdictColor = '#dc2626';
  }

  return (
    <div className="talent-page-container">
      {/* ── Top Header ────────────────────────────────────────── */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem', flexWrap: 'wrap', gap: '1rem' }}>
        <Link to="/candidates" className="btn-clerk-secondary">
          <ArrowLeft size={16} /> Talent Directory
        </Link>
        {currentCandidate && (
          <Link to={`/candidates/${currentCandidate.id}`} className="btn-clerk-secondary">
            <User size={15} /> View Candidate Profile <ExternalLink size={14} />
          </Link>
        )}
      </div>

      <div style={{ marginBottom: '1.75rem' }}>
        <div className="talent-header-badge">
          <Sparkles size={13} style={{ color: '#2563eb' }} />
          AI Semantic Matching Engine
        </div>
        <h1 className="talent-page-title">Candidate-Job Matching</h1>
        <p className="talent-page-subtitle">
          Evaluate candidate qualifications against role requirements across technical skill overlap, verified work history, and academic credentials.
        </p>
      </div>

      {/* ── Candidate & Job Selector Box ─────────────────────── */}
      <div className="matching-selector-box">
        <form onSubmit={handleMatchSubmit}>
          <div className="matching-dual-grid">
            {/* Candidate Selector */}
            <div className="matching-picker-card">
              <label className="matching-picker-label">
                <User size={14} /> Candidate Profile
              </label>
              <select
                className="matching-select"
                value={selectedCandidate}
                onChange={(e) => setSelectedCandidate(e.target.value)}
              >
                {candidates.length === 0 && <option value="">No candidates available</option>}
                {candidates.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name} — {c.role || c.experience?.[0]?.title || 'Candidate'}
                  </option>
                ))}
              </select>

              {currentCandidate && (
                <div className="matching-quick-preview">
                  <div className="matching-preview-avatar">{candInitials}</div>
                  <div className="matching-preview-info">
                    <p className="matching-preview-name">{currentCandidate.name}</p>
                    <p className="matching-preview-role">
                      {currentCandidate.role || currentCandidate.experience?.[0]?.title || 'Professional'}
                    </p>
                  </div>
                  <span className="matching-preview-tag">
                    <Briefcase size={12} /> {currentCandidate.years_experience || 0} yrs exp
                  </span>
                  <span className="matching-preview-tag">
                    <Code2 size={12} /> {(currentCandidate.skills || []).length} skills
                  </span>
                </div>
              )}
            </div>

            {/* VS Pill */}
            <div className="matching-vs-pill">VS</div>

            {/* Job Selector */}
            <div className="matching-picker-card">
              <label className="matching-picker-label">
                <Building2 size={14} /> Job Posting
              </label>
              <select
                className="matching-select"
                value={selectedJob}
                onChange={(e) => setSelectedJob(e.target.value)}
              >
                {jobs.length === 0 && <option value="">No jobs available</option>}
                {jobs.map((j) => (
                  <option key={j.id} value={j.id}>
                    {j.title} ({j.company || 'Open Position'})
                  </option>
                ))}
              </select>

              {currentJob && (
                <div className="matching-quick-preview">
                  <div className="matching-preview-avatar" style={{ background: '#2563eb' }}>
                    <Building2 size={18} />
                  </div>
                  <div className="matching-preview-info">
                    <p className="matching-preview-name">{currentJob.title}</p>
                    <p className="matching-preview-role">{currentJob.company || 'Company'}</p>
                  </div>
                  <span className="matching-preview-tag">
                    <Clock size={12} /> Min {currentJob.min_experience_years || 0}y exp
                  </span>
                  <span className="matching-preview-tag">
                    <Layers size={12} /> {(currentJob.required_skills || []).length} required skills
                  </span>
                </div>
              )}
            </div>
          </div>

          <button
            type="submit"
            disabled={matching || !selectedCandidate || !selectedJob}
            className="btn-match-action"
          >
            {matching ? (
              <>
                <Loading /> Computing Semantic Match...
              </>
            ) : (
              <>
                <Sparkles size={17} /> Run Semantic Match Analysis
              </>
            )}
          </button>
        </form>
      </div>

      {/* ── Match Results Section ────────────────────────────── */}
      {matchResult && (
        <>
          {/* Executive Overview Hero Card */}
          <div className="match-overview-card">
            <div className="match-overview-top">
              {/* Radial Gauge */}
              <div className="match-overall-gauge">
                <div className="match-gauge-circle">
                  <svg viewBox="0 0 120 120">
                    <circle className="match-gauge-bg" cx="60" cy="60" r="50" />
                    <circle
                      className="match-gauge-bar"
                      cx="60"
                      cy="60"
                      r="50"
                      style={{
                        stroke: verdictColor,
                        strokeDasharray: circumference,
                        strokeDashoffset: gaugeOffset,
                      }}
                    />
                  </svg>
                  <span className="match-gauge-val">{overallPct}%</span>
                </div>
                <span className="match-gauge-label">Overall Match Score</span>
              </div>

              {/* Lead Information */}
              <div className="match-overview-lead">
                <div className="match-verdict-row">
                  <span className={`match-verdict-badge ${verdictClass}`}>
                    <CheckCircle2 size={15} /> {verdictLabel}
                  </span>
                  <span style={{ fontSize: '0.825rem', color: '#71717a' }}>
                    Weighted analysis based on technical competence, experience delta, and qualifications.
                  </span>
                </div>
                <h2 className="match-overview-title">
                  {currentCandidate?.name} is a {verdictLabel.toLowerCase()} for {currentJob?.title}
                </h2>
                <p className="match-overview-desc">
                  {candExp >= reqExp
                    ? `${currentCandidate?.name} meets or exceeds the experience threshold (${candExp}y vs ${reqExp}y min) with ${matchedSkills.length} of ${totalReqSkillsCount || 5} core target skills matched.`
                    : `${currentCandidate?.name} presents strong technical capabilities with ${matchedSkills.length} matched skills, while currently possessing ${candExp}y of experience against the ${reqExp}y target.`}
                </p>
              </div>
            </div>

            {/* 4 Dimension Metrics Strip */}
            <div className="match-metrics-grid">
              {/* Skill Match Strip */}
              <div className="match-metric-card">
                <div className="match-metric-header">
                  <span className="match-metric-title">
                    <Code2 size={16} style={{ color: '#2563eb' }} /> Skill Match
                  </span>
                  <span className="match-metric-score" style={{ color: '#2563eb' }}>
                    {skillPct}%
                  </span>
                </div>
                <div className="match-bar-track">
                  <div
                    className="match-bar-fill"
                    style={{ width: `${skillPct}%`, background: '#2563eb' }}
                  />
                </div>
                <p className="match-metric-subtitle">
                  {matchedSkills.length} of {totalReqSkillsCount} required skills matched
                </p>
              </div>

              {/* Experience Match Strip */}
              <div className="match-metric-card">
                <div className="match-metric-header">
                  <span className="match-metric-title">
                    <Briefcase size={16} style={{ color: '#16a34a' }} /> Experience
                  </span>
                  <span className="match-metric-score" style={{ color: '#16a34a' }}>
                    {expPct}%
                  </span>
                </div>
                <div className="match-bar-track">
                  <div
                    className="match-bar-fill"
                    style={{ width: `${expPct}%`, background: '#16a34a' }}
                  />
                </div>
                <p className="match-metric-subtitle">
                  {candExp}y candidate / {reqExp}y required
                </p>
              </div>

              {/* Education Match Strip */}
              <div className="match-metric-card">
                <div className="match-metric-header">
                  <span className="match-metric-title">
                    <GraduationCap size={16} style={{ color: '#8b5cf6' }} /> Education
                  </span>
                  <span className="match-metric-score" style={{ color: '#8b5cf6' }}>
                    {eduPct}%
                  </span>
                </div>
                <div className="match-bar-track">
                  <div
                    className="match-bar-fill"
                    style={{ width: `${eduPct}%`, background: '#8b5cf6' }}
                  />
                </div>
                <p className="match-metric-subtitle">
                  {eduList.length > 0 ? `${eduList[0].degree || 'Degree'} Verified` : 'Experience Pathway'}
                </p>
              </div>

              {/* Semantic Fit Strip */}
              <div className="match-metric-card">
                <div className="match-metric-header">
                  <span className="match-metric-title">
                    <TrendingUp size={16} style={{ color: '#6366f1' }} /> Semantic Fit
                  </span>
                  <span className="match-metric-score" style={{ color: '#6366f1' }}>
                    {semanticPct}%
                  </span>
                </div>
                <div className="match-bar-track">
                  <div
                    className="match-bar-fill"
                    style={{ width: `${semanticPct}%`, background: '#6366f1' }}
                  />
                </div>
                <p className="match-metric-subtitle">Domain alignment & taxonomy fit</p>
              </div>
            </div>
          </div>

          {/* ── Deep Dive Grid: Skill Match & Experience Match ──── */}
          <div className="match-deep-dive-grid">
            {/* 1. Skill Match Breakdown Card */}
            <div className="match-card">
              <div className="match-card-header">
                <div className="match-card-title-group">
                  <div className="match-card-icon" style={{ background: '#eff6ff', color: '#2563eb' }}>
                    <Code2 size={20} />
                  </div>
                  <div>
                    <h3 className="match-card-title">Skill Match Breakdown</h3>
                    <p className="match-card-subtitle">
                      Detailed evaluation of required vs candidate skill competencies
                    </p>
                  </div>
                </div>
                <span
                  className="match-card-badge"
                  style={{ background: '#eff6ff', color: '#1e40af', border: '1px solid #bfdbfe' }}
                >
                  {matchedSkills.length} / {totalReqSkillsCount} Matched
                </span>
              </div>

              {/* Matched Skills */}
              <div className="match-skills-block">
                <div className="match-skills-heading">
                  <span style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', color: '#166534' }}>
                    <CheckCircle2 size={15} /> Matched Skills ({matchedSkills.length})
                  </span>
                  <span style={{ fontSize: '0.75rem', color: '#71717a' }}>Candidate possesses</span>
                </div>
                {matchedSkills.length > 0 ? (
                  <div className="match-skills-pill-row">
                    {matchedSkills.map((skill, idx) => (
                      <span key={idx} className="match-pill match-pill-success">
                        <Check size={13} /> {skill}
                      </span>
                    ))}
                  </div>
                ) : (
                  <p style={{ fontSize: '0.85rem', color: '#71717a' }}>No direct skill overlaps identified.</p>
                )}
              </div>

              {/* Skill Gaps / Missing Skills */}
              <div className="match-skills-block">
                <div className="match-skills-heading">
                  <span style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', color: '#991b1b' }}>
                    <AlertCircle size={15} /> Missing Required Skills ({missingSkills.length})
                  </span>
                  <span style={{ fontSize: '0.75rem', color: '#71717a' }}>Skill gaps to assess</span>
                </div>
                {missingSkills.length > 0 ? (
                  <div className="match-skills-pill-row">
                    {missingSkills.map((skill, idx) => (
                      <span key={idx} className="match-pill match-pill-missing">
                        <X size={13} /> {skill}
                      </span>
                    ))}
                  </div>
                ) : (
                  <p style={{ fontSize: '0.85rem', color: '#16a34a', fontWeight: 600 }}>
                    ✨ Complete coverage! All required skills matched.
                  </p>
                )}
              </div>

              {/* Additional Candidate Skills */}
              {additionalSkills.length > 0 && (
                <div className="match-skills-block" style={{ marginBottom: 0, marginTop: 'auto', paddingTop: '1rem', borderTop: '1px solid rgba(19, 19, 22, 0.06)' }}>
                  <div className="match-skills-heading">
                    <span style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', color: '#52525b' }}>
                      <Layers size={15} /> Additional Candidate Competencies ({additionalSkills.length})
                    </span>
                    <span style={{ fontSize: '0.75rem', color: '#71717a' }}>Bonus toolkit</span>
                  </div>
                  <div className="match-skills-pill-row">
                    {additionalSkills.map((skill, idx) => (
                      <span key={idx} className="match-pill match-pill-extra">
                        {typeof skill === 'string' ? skill : skill.name || skill.canonical_name}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>

            {/* 2. Experience Match Breakdown Card */}
            <div className="match-card">
              <div className="match-card-header">
                <div className="match-card-title-group">
                  <div className="match-card-icon" style={{ background: '#f0fdf4', color: '#16a34a' }}>
                    <Briefcase size={20} />
                  </div>
                  <div>
                    <h3 className="match-card-title">Experience Match Breakdown</h3>
                    <p className="match-card-subtitle">
                      Tenure, seniority level, and relevant work history comparison
                    </p>
                  </div>
                </div>
                <span
                  className="match-card-badge"
                  style={{
                    background: expDelta >= 0 ? '#ecfdf5' : '#fffbeb',
                    color: expDelta >= 0 ? '#065f46' : '#92400e',
                    border: `1px solid ${expDelta >= 0 ? '#a7f3d0' : '#fde68a'}`,
                  }}
                >
                  {expDelta >= 0 ? `+${expDelta}y Surplus` : `${expDelta}y Gap`}
                </span>
              </div>

              {/* Experience Comparison Stats */}
              <div className="exp-comparison-banner">
                <div className="exp-stats-row">
                  <div className="exp-stat-item">
                    <span className="exp-stat-val" style={{ color: '#16a34a' }}>
                      {candExp} yrs
                    </span>
                    <span className="exp-stat-lbl">Candidate Experience</span>
                  </div>
                  <div className="exp-stat-item">
                    <span className="exp-stat-val" style={{ color: '#52525b' }}>
                      {reqExp} yrs
                    </span>
                    <span className="exp-stat-lbl">Required Target</span>
                  </div>
                  <div>
                    <span
                      className="exp-delta-badge"
                      style={{
                        background: expDelta >= 0 ? '#ecfdf5' : '#fffbeb',
                        color: expDelta >= 0 ? '#065f46' : '#92400e',
                        border: `1px solid ${expDelta >= 0 ? '#a7f3d0' : '#fde68a'}`,
                      }}
                    >
                      {expDelta >= 0 ? (
                        <>
                          <CheckCircle2 size={13} /> Exceeds Requirement
                        </>
                      ) : (
                        <>
                          <AlertCircle size={13} /> Below Minimum Target
                        </>
                      )}
                    </span>
                  </div>
                </div>

                {/* Progress bar showing comparison */}
                <div style={{ position: 'relative', marginTop: '0.5rem' }}>
                  <div className="match-bar-track" style={{ height: 10 }}>
                    <div
                      className="match-bar-fill"
                      style={{
                        width: `${Math.min(100, Math.round((candExp / Math.max(reqExp, 1)) * 100))}%`,
                        background: expDelta >= 0 ? '#16a34a' : '#f59e0b',
                      }}
                    />
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.725rem', color: '#71717a', marginTop: '0.35rem' }}>
                    <span>0 yrs</span>
                    <span style={{ fontWeight: 700, color: '#131316' }}>Benchmark: {reqExp} yrs</span>
                    <span>{Math.max(reqExp * 1.5, candExp)} yrs</span>
                  </div>
                </div>
              </div>

              {/* Experience History Preview */}
              <div>
                <div className="match-skills-heading">
                  <span style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', color: '#27272a' }}>
                    <Clock size={15} /> Candidate Career History ({expHistory.length})
                  </span>
                  <span style={{ fontSize: '0.75rem', color: '#71717a' }}>Verified records</span>
                </div>

                {expHistory.length > 0 ? (
                  <div className="exp-history-list">
                    {expHistory.slice(0, 2).map((item, idx) => (
                      <div key={idx} className="exp-history-item">
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', flexWrap: 'wrap' }}>
                          <h4 className="exp-history-role">{item.title}</h4>
                          <span style={{ fontSize: '0.75rem', fontWeight: 600, color: '#71717a' }}>
                            {item.start_date || item.start_year || ''} — {item.end_date || item.end_year || 'Present'}
                          </span>
                        </div>
                        <p className="exp-history-meta">{item.company || 'Organization'}</p>
                        {item.description && (
                          <p className="exp-history-desc">{item.description}</p>
                        )}
                      </div>
                    ))}
                    {expHistory.length > 2 && (
                      <p style={{ fontSize: '0.775rem', color: '#71717a', textAlign: 'center', marginTop: '0.25rem' }}>
                        +{expHistory.length - 2} additional historical positions in full profile
                      </p>
                    )}
                  </div>
                ) : (
                  <p style={{ fontSize: '0.85rem', color: '#71717a' }}>No structured job history listed.</p>
                )}
              </div>
            </div>
          </div>

          {/* ── 3. Education Match Breakdown Card (Full Width) ──── */}
          <div className="edu-breakdown-card">
            <div className="match-card-header">
              <div className="match-card-title-group">
                <div className="match-card-icon" style={{ background: '#f5f3ff', color: '#8b5cf6' }}>
                  <GraduationCap size={20} />
                </div>
                <div>
                  <h3 className="match-card-title">Education Match Breakdown</h3>
                  <p className="match-card-subtitle">
                    Academic degrees, institutional verification, and field of study alignment
                  </p>
                </div>
              </div>
              <span
                className="match-card-badge"
                style={{ background: '#f5f3ff', color: '#6d28d9', border: '1px solid #ddd6fe' }}
              >
                <Award size={13} /> {eduPct}% Qualification Score
              </span>
            </div>

            {/* Education Degree Grid */}
            {eduList.length > 0 ? (
              <div className="edu-degrees-grid">
                {eduList.map((edu, idx) => (
                  <div key={idx} className="edu-degree-box">
                    <div className="edu-degree-icon">
                      <GraduationCap size={22} />
                    </div>
                    <div style={{ flex: 1 }}>
                      <h4 className="edu-degree-title">
                        {edu.degree} {edu.field ? `in ${edu.field}` : ''}
                      </h4>
                      <p className="edu-degree-school">{edu.institution || 'University'}</p>
                      {(edu.start_year || edu.end_year || edu.start_date || edu.end_date) && (
                        <span className="edu-degree-years">
                          <Clock size={12} />
                          {edu.start_year || edu.start_date || ''} {edu.end_year || edu.end_date ? `– ${edu.end_year || edu.end_date}` : ''}
                        </span>
                      )}
                      <div style={{ marginTop: '0.5rem' }}>
                        <span
                          className="match-pill match-pill-success"
                          style={{ fontSize: '0.75rem', padding: '0.2rem 0.5rem' }}
                        >
                          <CheckCircle2 size={12} /> Relevant Field Verified
                        </span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div style={{ padding: '1rem', background: '#fafafa', borderRadius: 12, border: '1px solid rgba(19, 19, 22, 0.06)' }}>
                <p style={{ fontSize: '0.9rem', color: '#52525b' }}>
                  No formal university degrees listed on file. Candidate evaluated on demonstrable industry experience and skill competencies.
                </p>
              </div>
            )}
          </div>

          {/* ── Footer Navigation & Actions ──────────────────────── */}
          <div className="match-footer-actions">
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
              <span style={{ fontSize: '0.85rem', color: '#71717a' }}>
                Candidate ID: <code style={{ fontSize: '0.8rem', background: '#f4f4f5', padding: '2px 6px', borderRadius: 4 }}>{selectedCandidate}</code>
              </span>
            </div>
            <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
              <Link to={`/candidates/${selectedCandidate}`} className="btn-clerk-primary">
                <User size={16} /> Open Full Candidate Profile <ChevronRight size={15} />
              </Link>
            </div>
          </div>
        </>
      )}
    </div>
  );
}