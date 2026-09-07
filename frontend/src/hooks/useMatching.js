import { useState } from 'react';
import { matchCandidateToJob } from '../services/matchingApi';

export function useMatching() {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const match = async (candidateId, jobId, weights) => {
    setLoading(true);
    try {
      const { data } = await matchCandidateToJob({ candidate_id: candidateId, job_id: jobId, weights });
      setResult(data);
      return data;
    } finally {
      setLoading(false);
    }
  };

  return { match, result, loading };
}