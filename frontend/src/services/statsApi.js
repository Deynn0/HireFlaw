import api from './api';
import { MOCK_CANDIDATES, MOCK_JOBS } from './mockCandidates';

export const getStats = async () => {
  try {
    const res = await api.get('/stats');
    if (res.data) return res;
  } catch (err) {
    console.warn('Backend stats unavailable, providing fallback metrics:', err.message);
  }

  return {
    data: {
      candidates: MOCK_CANDIDATES.length,
      resumes_parsed: 14,
      jobs: MOCK_JOBS.length,
      matches: 12,
    },
  };
};
