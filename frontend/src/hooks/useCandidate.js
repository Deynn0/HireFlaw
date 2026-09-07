import { useState, useEffect } from 'react';
import { getCandidate } from '../services/candidateApi';

export function useCandidate(id) {
  const [candidate, setCandidate] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    getCandidate(id)
      .then(r => setCandidate(r.data))
      .catch(e => setError(e.message))
      .finally(() => setLoading(false));
  }, [id]);

  return { candidate, loading, error };
}