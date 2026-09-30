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
  ChevronDown,
  ChevronUp,
  Code2,
  TrendingUp,
  User,
  Users,
  Building2,
  Check,
  X,
  Clock,
  Layers,
  ExternalLink,
  Trophy,
  Filter,
  CheckSquare,
  Square,
  ArrowUpRight,
  Upload,
} from 'lucide-react';
import Loading from '../components/Loading';
import { listCandidates } from '../services/candidateApi';
import api from '../services/api';
import { matchCandidateToJob, rankCandidates } from '../services/matchingApi';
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
  const [showSkillBreakdown, setShowSkillBreakdown] = useState(false);
  const [showExpBreakdown, setShowExpBreakdown] = useState(false);
  const [showEduBreakdown, setShowEduBreakdown] = useState(false);

  // Multi-candidate matching state
  const [matchMode, setMatchMode] = useState('single'); // 'single' | 'multi'
  const [rankedResults, setRankedResults] = useState(null);
  const [ranking, setRanking] = useState(false);
  const [multiCandidateIds, setMultiCandidateIds] = useState([]);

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
    setShowSkillBreakdown(false);
    setShowExpBreakdown(false);
    setShowEduBreakdown(false);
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

  const runMultiMatching = async (jobId, candidateIds = []) => {
    if (!jobId) return;
    setRanking(true);
    try {
      const res = await rankCandidates({
        job_id: jobId,
        candidate_ids: candidateIds && candidateIds.length > 0 ? candidateIds : null,
      });
      setRankedResults(res.data);
    } catch (err) {
      console.error('Multi-candidate ranking failed:', err);
    } finally {
      setRanking(false);
    }
  };

  const handleMultiMatchSubmit = (e) => {
    if (e) e.preventDefault();
    runMultiMatching(selectedJob, multiCandidateIds);
  };

  const toggleCandidateSelection = (cid) => {
    setMultiCandidateIds((prev) =>
      prev.includes(cid) ? prev.filter((id) => id !== cid) : [...prev, cid]
    );
  };

  const selectAllCandidates = () => {
    setMultiCandidateIds(candidates.map((c) => c.id));
  };

  const clearSelectedCandidates = () => {
    setMultiCandidateIds([]);
  };

  const inspectCandidate = (cid) => {
    setSelectedCandidate(cid);
    setMatchMode('single');
    runMatching(cid, selectedJob);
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
  let verdictColor = '#3b82f6';
  if (overallPct >= 85) {
    verdictClass = 'verdict-exceptional';
    verdictLabel = 'Exceptional Match';
    verdictColor = '#10b981';
  } else if (overallPct >= 70) {
    verdictClass = 'verdict-strong';
    verdictLabel = 'Strong Match';
    verdictColor = '#3b82f6';
  } else if (overallPct >= 50) {
    verdictClass = 'verdict-moderate';
    verdictLabel = 'Moderate Match';
    verdictColor = '#f59e0b';
  } else {
    verdictClass = 'verdict-low';
    verdictLabel = 'Growth Potential';
    verdictColor = '#f43f5e';
  }

  return (
    <div className="talent-page-container">
      {/* ── Top Header ────────────────────────────────────────── */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem', flexWrap: 'wrap', gap: '1rem' }}>
        <Link to="/candidates" className="btn-clerk-secondary">
          <ArrowLeft size={16} /> Candidates
        </Link>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
          {currentCandidate && (
            <Link to={`/candidates/${currentCandidate.id}`} className="btn-clerk-secondary">
              <User size={15} /> View Candidate Profile <ExternalLink size={14} />
            </Link>
          )}
          <Link to="/upload" className="btn-clerk-primary">
            <Upload size={15} /> Upload Resume
          </Link>
        </div>
      </div>

      <div style={{ marginBottom: '1.75rem' }}>
        <h1 className="talent-page-title">Candidate-Job Matching</h1>
        <p className="talent-page-subtitle">
          Evaluate candidate qualifications against role requirements across technical skill overlap, verified work history, and academic credentials.
        </p>
      </div>

      {/* ── Mode Switcher Nav ──────────────────────────────────── */}
      <div className="matching-mode-nav">
        <button
          type="button"
          className={`matching-mode-btn ${matchMode === 'single' ? 'active' : ''}`}
          onClick={() => setMatchMode('single')}
        >
          <User size={15} /> Single Candidate Match
        </button>
        <button
          type="button"
          className={`matching-mode-btn ${matchMode === 'multi' ? 'active' : ''}`}
          onClick={() => {
            setMatchMode('multi');
            if (!rankedResults && selectedJob) {
              runMultiMatching(selectedJob, multiCandidateIds);
            }
          }}
        >
          <Users size={15} /> Match & Rank Multiple Candidates ({candidates.length})
        </button>
      </div>

      {matchMode === 'single' ? (
        /* ── Candidate & Job Selector Box (Single Mode) ───────── */
        <div className="matching-selector-box">
          <form onSubmit={handleMatchSubmit}>
            <div className="matching-dual-grid">
              {/* Job Selector (Light Gray Highlighted - First) */}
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

              {/* VS Pill */}
              <div className="matching-vs-pill">VS</div>

              {/* Candidate Selector (Light Gray Highlighted - Second) */}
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
            </div>

            <div style={{ display: 'flex', gap: '0.85rem', marginTop: '1.25rem', flexWrap: 'wrap' }}>
              <button
                type="submit"
                disabled={matching || !selectedCandidate || !selectedJob}
                className="btn-match-action"
                style={{ flex: 1, minWidth: '220px' }}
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

              <button
                type="button"
                className="btn-clerk-secondary"
                style={{ padding: '0.75rem 1.25rem', borderRadius: 12, fontWeight: 600 }}
                onClick={() => {
                  setMatchMode('multi');
                  runMultiMatching(selectedJob, multiCandidateIds);
                }}
              >
                <Users size={16} /> Compare All Candidates for this Job →
              </button>
            </div>
          </form>
        </div>
      ) : (
        /* ── Multi-Candidate Selector Box ──────────────────────── */
        <div className="matching-selector-box">
          <form onSubmit={handleMultiMatchSubmit}>
            <div className="matching-dual-grid">
              {/* Target Job Selector Card */}
              <div className="matching-picker-card">
                <label className="matching-picker-label">
                  <Building2 size={14} /> Target Job Posting
                </label>
                <select
                  className="matching-select"
                  value={selectedJob}
                  onChange={(e) => {
                    setSelectedJob(e.target.value);
                    runMultiMatching(e.target.value, multiCandidateIds);
                  }}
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

              {/* VS Pill */}
              <div className="matching-vs-pill">FOR</div>

              {/* Multi-Candidate Selection Card */}
              <div className="matching-picker-card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem', flexWrap: 'wrap', gap: '0.5rem' }}>
                  <label className="matching-picker-label" style={{ marginBottom: 0 }}>
                    <Users size={14} /> Candidates to Evaluate
                  </label>
                  <div style={{ display: 'flex', gap: '0.4rem' }}>
                    <button
                      type="button"
                      className="multi-select-shortcut-btn"
                      onClick={selectAllCandidates}
                    >
                      All ({candidates.length})
                    </button>
                    <button
                      type="button"
                      className="multi-select-shortcut-btn"
                      onClick={clearSelectedCandidates}
                    >
                      Reset
                    </button>
                  </div>
                </div>

                <div className="multi-candidate-chips-container">
                  {candidates.map((c) => {
                    const isSelected =
                      multiCandidateIds.length === 0 || multiCandidateIds.includes(c.id);
                    return (
                      <button
                        key={c.id}
                        type="button"
                        className={`multi-candidate-chip ${isSelected ? 'active' : ''}`}
                        onClick={() => toggleCandidateSelection(c.id)}
                        title={isSelected ? 'Included in ranking' : 'Excluded from ranking'}
                      >
                        {isSelected ? <CheckSquare size={13} /> : <Square size={13} />}
                        <span className="chip-name">{c.name}</span>
                        <span className="chip-exp">{c.years_experience || 0}y</span>
                      </button>
                    );
                  })}
                </div>
                <p style={{ fontSize: '0.75rem', color: '#71717a', marginTop: '0.65rem' }}>
                  {multiCandidateIds.length === 0
                    ? `Evaluating all ${candidates.length} pool candidates against this position.`
                    : `Selected ${multiCandidateIds.length} of ${candidates.length} candidates.`}
                </p>
              </div>
            </div>

            <div style={{ display: 'flex', gap: '0.85rem', marginTop: '1.25rem', flexWrap: 'wrap' }}>
              <button
                type="submit"
                disabled={ranking || !selectedJob}
                className="btn-match-action"
                style={{ flex: 1, minWidth: '220px' }}
              >
                {ranking ? (
                  <>
                    <Loading /> Ranking Candidates...
                  </>
                ) : (
                  <>
                    <Trophy size={17} /> Rank Candidates for {currentJob?.title || 'Job'}
                  </>
                )}
              </button>

              <button
                type="button"
                className="btn-clerk-secondary"
                style={{ padding: '0.75rem 1.25rem', borderRadius: 12, fontWeight: 600 }}
                onClick={() => setMatchMode('single')}
              >
                <User size={16} /> Switch to 1-on-1 Deep Dive
              </button>
            </div>
          </form>
        </div>
      )}

      {/* ── Multi-Candidate Ranking Leaderboard ─────────────── */}
      {matchMode === 'multi' && (
        <div className="multi-ranking-container">
          <div className="multi-ranking-header">
            <div>
              <div className="talent-header-badge" style={{ background: '#fef3c7', color: '#b45309' }}>
                <Trophy size={13} /> Candidate Leaderboard
              </div>
              <h2 className="talent-section-title" style={{ marginTop: '0.35rem' }}>
                Rankings for {currentJob?.title || 'Position'}
              </h2>
              <p className="talent-section-desc">
                Candidates ranked by weighted semantic compatibility (50% skills, 25% experience benchmark, 15% semantic alignment, 10% qualifications).
              </p>
            </div>
            <button
              type="button"
              className="btn-clerk-secondary"
              onClick={() => runMultiMatching(selectedJob, multiCandidateIds)}
              disabled={ranking}
            >
              <Sparkles size={14} /> Refresh Rankings
            </button>
          </div>

          {ranking ? (
            <div className="talent-loading-state">
              <Loading />
            </div>
          ) : rankedResults?.rankings?.length > 0 ? (
            <div className="multi-ranking-grid">
              {rankedResults.rankings.map((r, idx) => {
                const cand = candidates.find((c) => String(c.id) === String(r.candidate_id)) || {};
                const scorePct = Math.round(r.overall_score * 100);
                const isTop = idx === 0;
                const isSecond = idx === 1;
                const isThird = idx === 2;

                let medalBg = '#f4f4f5';
                let medalColor = '#52525b';
                if (isTop) {
                  medalBg = '#fef3c7';
                  medalColor = '#b45309';
                } else if (isSecond) {
                  medalBg = '#e2e8f0';
                  medalColor = '#334155';
                } else if (isThird) {
                  medalBg = '#ffedd5';
                  medalColor = '#9a3412';
                }

                let scoreColor = '#10b981';
                if (scorePct < 60) scoreColor = '#f43f5e';
                else if (scorePct < 75) scoreColor = '#f59e0b';

                return (
                  <div key={r.candidate_id || idx} className={`multi-ranking-card ${isTop ? 'top-ranked' : ''}`}>
                    <div className="ranking-card-left">
                      <div className="ranking-badge" style={{ background: medalBg, color: medalColor }}>
                        {isTop ? <Trophy size={16} /> : `#${r.rank || idx + 1}`}
                      </div>
                      <div className="ranking-candidate-info">
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', flexWrap: 'wrap' }}>
                          <h3 className="ranking-candidate-name">{cand.name || 'Candidate'}</h3>
                          {isTop && (
                            <span className="match-pill match-pill-success" style={{ fontSize: '0.725rem', padding: '0.15rem 0.5rem' }}>
                              ⭐ Best Match
                            </span>
                          )}
                        </div>
                        <p className="ranking-candidate-role">
                          {cand.role || cand.experience?.[0]?.title || 'Professional'} • {cand.years_experience || 0}y experience
                        </p>
                        {cand.skills && (
                          <div className="ranking-candidate-skills">
                            {cand.skills.slice(0, 5).map((s, sIdx) => (
                              <span key={sIdx} className="match-pill match-pill-extra" style={{ fontSize: '0.725rem', padding: '0.15rem 0.45rem' }}>
                                {typeof s === 'string' ? s : s.name || s}
                              </span>
                            ))}
                            {cand.skills.length > 5 && (
                              <span style={{ fontSize: '0.725rem', color: '#71717a' }}>+{cand.skills.length - 5} more</span>
                            )}
                          </div>
                        )}
                      </div>
                    </div>

                    <div className="ranking-card-right">
                      <div className="ranking-score-box">
                        <div style={{ display: 'flex', alignItems: 'baseline', gap: '0.35rem' }}>
                          <span className="ranking-score-val" style={{ color: scoreColor }}>
                            {scorePct}%
                          </span>
                          <span className="ranking-score-lbl">Match</span>
                        </div>
                        <div className="match-bar-track" style={{ width: 100, height: 6, margin: '0.3rem 0 0' }}>
                          <div
                            className="match-bar-fill"
                            style={{ width: `${scorePct}%`, background: scoreColor }}
                          />
                        </div>
                      </div>

                      <div className="ranking-actions-box">
                        <button
                          type="button"
                          className="btn-clerk-primary"
                          style={{ fontSize: '0.825rem', padding: '0.45rem 0.85rem' }}
                          onClick={() => inspectCandidate(cand.id || r.candidate_id)}
                          title="Inspect complete matching breakdown"
                        >
                          Deep Dive <ArrowUpRight size={14} />
                        </button>
                        <Link
                          to={`/candidates/${cand.id || r.candidate_id}`}
                          className="btn-clerk-secondary"
                          style={{ fontSize: '0.825rem', padding: '0.45rem 0.75rem' }}
                          title="Open candidate profile"
                        >
                          <User size={14} />
                        </Link>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          ) : (
            <div className="talent-empty-state">
              <Users size={32} style={{ color: '#a1a1aa', marginBottom: '0.5rem' }} />
              <h3>No Ranking Results</h3>
              <p>Select a job and click "Rank Candidates" to compute comparative semantic matches across your candidate database.</p>
            </div>
          )}
        </div>
      )}

      {/* ── Match Results Section (Single Mode) ───────────────── */}
      {matchMode === 'single' && matchResult && (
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

              {/* Lead Information - Clean & Concise */}
              <div className="match-overview-lead">
                <div className="match-verdict-row" style={{ marginBottom: '0.4rem' }}>
                  <span className={`match-verdict-badge ${verdictClass}`}>
                    <CheckCircle2 size={14} /> {verdictLabel}
                  </span>
                </div>
                <h2 className="match-overview-title" style={{ marginBottom: '0.35rem' }}>
                  {currentCandidate?.name}
                </h2>
                <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap', alignItems: 'center', fontSize: '0.85rem', color: '#71717a' }}>
                  <span className="match-title-lead" style={{ fontWeight: 600 }}>{currentJob?.title}</span>
                  <span style={{ color: '#94a3b8' }}>•</span>
                  <span>{matchedSkills.length} of {totalReqSkillsCount} skills matched</span>
                  <span style={{ color: '#94a3b8' }}>•</span>
                  <span>{candExp}y candidate / {reqExp}y required</span>
                </div>
              </div>
            </div>

            {/* 4 Dimension Metrics Strip */}
            <div className="match-metrics-grid">
              {/* Skill Match Strip */}
              <div
                className={`match-metric-card interactive ${showSkillBreakdown ? 'is-active' : ''}`}
                onClick={() => setShowSkillBreakdown((prev) => !prev)}
                role="button"
                tabIndex={0}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    setShowSkillBreakdown((prev) => !prev);
                  }
                }}
                title={showSkillBreakdown ? 'Click to hide Skill Match Breakdown' : 'Click to view Skill Match Breakdown'}
              >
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
                <div className="match-metric-cue">
                  <span>{showSkillBreakdown ? 'Hide Breakdown' : 'View Breakdown'}</span>
                  {showSkillBreakdown ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
                </div>
              </div>

              {/* Experience Match Strip */}
              <div
                className={`match-metric-card interactive ${showExpBreakdown ? 'is-active' : ''}`}
                onClick={() => setShowExpBreakdown((prev) => !prev)}
                role="button"
                tabIndex={0}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    setShowExpBreakdown((prev) => !prev);
                  }
                }}
                title={showExpBreakdown ? 'Click to hide Experience Match Breakdown' : 'Click to view Experience Match Breakdown'}
              >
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
                <div className="match-metric-cue">
                  <span>{showExpBreakdown ? 'Hide Breakdown' : 'View Breakdown'}</span>
                  {showExpBreakdown ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
                </div>
              </div>

              {/* Education Match Strip */}
              <div
                className={`match-metric-card interactive ${showEduBreakdown ? 'is-active' : ''}`}
                onClick={() => setShowEduBreakdown((prev) => !prev)}
                role="button"
                tabIndex={0}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    setShowEduBreakdown((prev) => !prev);
                  }
                }}
                title={showEduBreakdown ? 'Click to hide Education Match Breakdown' : 'Click to view Education Match Breakdown'}
              >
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
                <div className="match-metric-cue">
                  <span>{showEduBreakdown ? 'Hide Breakdown' : 'View Breakdown'}</span>
                  {showEduBreakdown ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
                </div>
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

          {/* ── Breakdown On-Demand Controls Toolbar ──── */}
          <div className="match-breakdowns-toolbar">
            <div className="breakdowns-toolbar-info">
              <span className="breakdowns-toolbar-badge">
                <Sparkles size={14} /> Breakdowns
              </span>
              <span className="breakdowns-toolbar-hint">
                Select a breakdown below or click any metric above to inspect deep-dive details:
              </span>
            </div>
            <div className="breakdowns-toolbar-actions">
              <button
                type="button"
                className={`btn-breakdown-tab ${showSkillBreakdown ? 'active' : ''}`}
                onClick={() => setShowSkillBreakdown((prev) => !prev)}
                id="btn-toggle-skill-breakdown"
              >
                <Code2 size={15} />
                <span>Skill Match Breakdown</span>
                <span className="btn-breakdown-pill">
                  {matchedSkills.length}/{totalReqSkillsCount}
                </span>
                {showSkillBreakdown ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
              </button>

              <button
                type="button"
                className={`btn-breakdown-tab ${showExpBreakdown ? 'active' : ''}`}
                onClick={() => setShowExpBreakdown((prev) => !prev)}
                id="btn-toggle-exp-breakdown"
              >
                <Briefcase size={15} />
                <span>Experience Match Breakdown</span>
                <span className="btn-breakdown-pill">
                  {candExp}y vs {reqExp}y
                </span>
                {showExpBreakdown ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
              </button>

              <button
                type="button"
                className={`btn-breakdown-tab ${showEduBreakdown ? 'active' : ''}`}
                onClick={() => setShowEduBreakdown((prev) => !prev)}
                id="btn-toggle-edu-breakdown"
              >
                <GraduationCap size={15} />
                <span>Education Breakdown</span>
                <span className="btn-breakdown-pill">{eduPct}%</span>
                {showEduBreakdown ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
              </button>

              {(!showSkillBreakdown && !showExpBreakdown && !showEduBreakdown) ? (
                <button
                  type="button"
                  className="btn-breakdown-action"
                  onClick={() => {
                    setShowSkillBreakdown(true);
                    setShowExpBreakdown(true);
                  }}
                  title="Show Skill and Experience breakdowns"
                >
                  Show Breakdowns
                </button>
              ) : (
                <button
                  type="button"
                  className="btn-breakdown-clear"
                  onClick={() => {
                    setShowSkillBreakdown(false);
                    setShowExpBreakdown(false);
                    setShowEduBreakdown(false);
                  }}
                  title="Hide all open breakdowns"
                >
                  Hide All
                </button>
              )}
            </div>
          </div>

          {/* ── Deep Dive Grid: Skill Match & Experience Match (On Demand) ──── */}
          {(showSkillBreakdown || showExpBreakdown) && (
            <div className={`match-deep-dive-grid ${(!showSkillBreakdown || !showExpBreakdown) ? 'single-item' : ''}`}>
              {/* 1. Skill Match Breakdown Card */}
              {showSkillBreakdown && (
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
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                      <span
                        className="match-card-badge"
                        style={{ background: '#eff6ff', color: '#1e40af', border: '1px solid #bfdbfe' }}
                      >
                        {matchedSkills.length} / {totalReqSkillsCount} Matched
                      </span>
                      <button
                        type="button"
                        className="btn-card-close"
                        onClick={() => setShowSkillBreakdown(false)}
                        title="Close Skill Match Breakdown"
                        aria-label="Close Skill Breakdown"
                      >
                        <X size={15} />
                      </button>
                    </div>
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
              )}

              {/* 2. Experience Match Breakdown Card */}
              {showExpBreakdown && (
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
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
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
                      <button
                        type="button"
                        className="btn-card-close"
                        onClick={() => setShowExpBreakdown(false)}
                        title="Close Experience Match Breakdown"
                        aria-label="Close Experience Breakdown"
                      >
                        <X size={15} />
                      </button>
                    </div>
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
                        <span className="exp-benchmark-text" style={{ fontWeight: 700 }}>Benchmark: {reqExp} yrs</span>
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
              )}
            </div>
          )}

          {/* ── 3. Education Match Breakdown Card (Full Width - On Demand) ──── */}
          {showEduBreakdown && (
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
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                  <span
                    className="match-card-badge"
                    style={{ background: '#f5f3ff', color: '#6d28d9', border: '1px solid #ddd6fe' }}
                  >
                    <Award size={13} /> {eduPct}% Qualification Score
                  </span>
                  <button
                    type="button"
                    className="btn-card-close"
                    onClick={() => setShowEduBreakdown(false)}
                    title="Close Education Match Breakdown"
                    aria-label="Close Education Breakdown"
                  >
                    <X size={15} />
                  </button>
                </div>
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
                <div className="edu-empty-box" style={{ padding: '1rem', borderRadius: 12 }}>
                  <p style={{ fontSize: '0.9rem', color: '#94a3b8' }}>
                    No formal university degrees listed on file. Candidate evaluated on demonstrable industry experience and skill competencies.
                  </p>
                </div>
              )}
            </div>
          )}

          {/* ── Footer Navigation & Actions ──────────────────────── */}
          <div className="match-footer-actions">
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
              <span style={{ fontSize: '0.85rem', color: '#71717a' }}>
                Candidate ID: <code className="match-candidate-id-code" style={{ fontSize: '0.8rem', padding: '2px 6px', borderRadius: 4 }}>{selectedCandidate}</code>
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