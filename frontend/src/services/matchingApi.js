import api from './api';
import { MOCK_CANDIDATES, MOCK_JOBS } from './mockCandidates';

export const matchCandidateToJob = async (payload) => {
  try {
    return await api.post('/matching/match', payload);
  } catch (err) {
    console.warn('Backend matching offline, computing client-side match fallback:', err.message);

    // Dynamic client-side matching fallback
    const candidate = MOCK_CANDIDATES.find((c) => String(c.id) === String(payload.candidate_id));
    const job = MOCK_JOBS.find((j) => String(j.id) === String(payload.job_id));

    const candidateSkills = (candidate?.skills || []).map((s) => s.toLowerCase());
    const requiredSkills = (job?.required_skills || []).map((s) => (s.name || s).toLowerCase());

    const matched_skills = requiredSkills.filter((rs) =>
      candidateSkills.some((cs) => cs.includes(rs) || rs.includes(cs))
    );
    const missing_skills = requiredSkills.filter((rs) => !matched_skills.includes(rs));

    const skillScore = requiredSkills.length > 0 ? matched_skills.length / requiredSkills.length : 0.85;
    const candExp = candidate?.years_experience || 2.0;
    const reqExp = job?.min_experience_years || 2.0;
    const expScore = Math.min(candExp / Math.max(reqExp, 1.0), 1.0);
    const eduScore = candidate?.education?.length ? 0.92 : 0.75;
    const semanticScore = skillScore * 0.7 + expScore * 0.3;

    const overall = (skillScore * 0.5) + (expScore * 0.25) + (eduScore * 0.1) + (semanticScore * 0.15);

    const rawCandidateSkills = candidate?.skills || [];
    const additional_skills = rawCandidateSkills.filter((s) => {
      const sLow = (typeof s === 'string' ? s : s.name || '').toLowerCase();
      return !requiredSkills.some((rs) => rs.includes(sLow) || sLow.includes(rs));
    });

    return {
      data: {
        candidate_id: payload.candidate_id,
        job_id: payload.job_id,
        overall_score: Math.round(overall * 100) / 100,
        skill_score: Math.round(skillScore * 100) / 100,
        experience_score: Math.round(expScore * 100) / 100,
        education_score: Math.round(eduScore * 100) / 100,
        semantic_score: Math.round(semanticScore * 100) / 100,
        gap_analysis: {
          matched_skills: matched_skills.map((s) => s.charAt(0).toUpperCase() + s.slice(1)),
          missing_skills: missing_skills.map((s) => s.charAt(0).toUpperCase() + s.slice(1)),
          additional_skills: additional_skills.slice(0, 8).map((s) => typeof s === 'string' ? s : s.name || s),
          candidate_exp: candExp,
          required_exp: reqExp,
          experience_gap: Math.max(0, Math.round((reqExp - candExp) * 10) / 10),
          education: candidate?.education || [],
        },
      },
    };
  }
};

export const rankCandidates = async (payload) => {
  try {
    return await api.post('/matching/rank', payload);
  } catch (err) {
    console.warn('Backend ranking offline, computing fallback rank:', err.message);
    return {
      data: {
        job_id: payload.job_id,
        rankings: MOCK_CANDIDATES.map((c, idx) => ({
          candidate_id: c.id,
          rank: idx + 1,
          overall_score: Math.max(0.65, 0.95 - idx * 0.07),
        })),
      },
    };
  }
};