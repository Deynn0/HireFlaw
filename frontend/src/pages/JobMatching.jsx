import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import MatchScore from '../components/MatchScore';
import SkillGap from '../components/SkillGap';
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
        if (initialCandidateId && cList.some((c) => c.id === initialCandidateId)) {
          setSelectedCandidate(initialCandidateId);
        } else if (cList.length > 0) {
          setSelectedCandidate(cList[0].id);
        }
        if (jList.length > 0) {
          setSelectedJob(jList[0].id);
        }
      })
      .finally(() => setLoading(false));
  }, [initialCandidateId]);

  const handleMatch = async (e) => {
    if (e) e.preventDefault();
    if (!selectedCandidate || !selectedJob) return;
    setMatching(true);
    try {
      const res = await matchCandidateToJob({
        candidate_id: selectedCandidate,
        job_id: selectedJob,
      });
      setMatchResult(res.data);
    } catch (err) {
      console.error('Match failed:', err);
    } finally {
      setMatching(false);
    }
  };

  if (loading) return <Loading />;

  return (
    <div className="page">
      <h1 className="page-title">Candidate-Job Matching</h1>

      <div style={{ background: 'var(--bg-surface)', border: '1px solid var(--border)', borderRadius: 'var(--radius)', padding: '1.5rem', marginBottom: '1.5rem' }}>
        <form onSubmit={handleMatch} style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '1rem', alignItems: 'flex-end' }}>
          <div>
            <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 600, marginBottom: '0.4rem' }}>
              Select Candidate
            </label>
            <select
              value={selectedCandidate}
              onChange={e => setSelectedCandidate(e.target.value)}
              style={{ width: '100%', padding: '0.5rem', borderRadius: 6, border: '1px solid var(--border)', background: 'var(--bg-elevated)', color: 'var(--text-primary)' }}
            >
              {candidates.length === 0 && <option value="">No candidates available</option>}
              {candidates.map(c => (
                <option key={c.id} value={c.id}>{c.name} ({c.email})</option>
              ))}
            </select>
          </div>

          <div>
            <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 600, marginBottom: '0.4rem' }}>
              Select Job Description
            </label>
            <select
              value={selectedJob}
              onChange={e => setSelectedJob(e.target.value)}
              style={{ width: '100%', padding: '0.5rem', borderRadius: 6, border: '1px solid var(--border)', background: 'var(--bg-elevated)', color: 'var(--text-primary)' }}
            >
              {jobs.length === 0 && <option value="">No jobs available</option>}
              {jobs.map(j => (
                <option key={j.id} value={j.id}>{j.title} — {j.company}</option>
              ))}
            </select>
          </div>

          <div>
            <button
              type="submit"
              disabled={matching || !selectedCandidate || !selectedJob}
              className="btn btn-primary"
              style={{ width: '100%' }}
            >
              {matching ? 'Calculating...' : 'Run Semantic Match'}
            </button>
          </div>
        </form>
      </div>

      {matchResult && (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1.5rem' }}>
          <div style={{ background: 'var(--bg-surface)', border: '1px solid var(--border)', borderRadius: 'var(--radius)', padding: '1.5rem', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
            <MatchScore score={matchResult.overall_score} label="Overall Match Score" />
            <div style={{ display: 'flex', gap: '1.5rem', marginTop: '1.5rem', borderTop: '1px solid var(--border)', paddingTop: '1rem', width: '100%', justifyContent: 'space-around' }}>
              <div style={{ textAlign: 'center' }}>
                <span style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--accent)' }}>{Math.round(matchResult.skill_score * 100)}%</span>
                <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Skill Match</p>
              </div>
              <div style={{ textAlign: 'center' }}>
                <span style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--success)' }}>{Math.round(matchResult.experience_score * 100)}%</span>
                <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Experience</p>
              </div>
              <div style={{ textAlign: 'center' }}>
                <span style={{ fontSize: '1.1rem', fontWeight: 700, color: '#a371f7' }}>{Math.round(matchResult.education_score * 100)}%</span>
                <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Education</p>
              </div>
            </div>
          </div>

          <div style={{ background: 'var(--bg-surface)', border: '1px solid var(--border)', borderRadius: 'var(--radius)', padding: '1.5rem' }}>
            <SkillGap
              gaps={matchResult.gap_analysis?.missing_skills?.map(s => ({ canonical_name: s })) || []}
            />

            {matchResult.gap_analysis?.matched_skills?.length > 0 && (
              <div style={{ marginTop: '1.25rem' }}>
                <h4 style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--success)', marginBottom: '0.5rem' }}>
                  Matched Skills ({matchResult.gap_analysis.matched_skills.length})
                </h4>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
                  {matchResult.gap_analysis.matched_skills.map((s, i) => (
                    <span key={i} className="skill-badge" style={{ borderColor: 'var(--success)', color: 'var(--success)' }}>
                      {s}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}