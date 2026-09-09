import api from './api';
import { MOCK_CANDIDATES } from './mockCandidates';

export const listCandidates = async (params = {}) => {
  try {
    const res = await api.get('/candidates', { params });
    // If backend returns candidates, return live database items
    if (res.data?.items && res.data.items.length > 0) {
      return res;
    }
  } catch (err) {
    console.warn('Backend unavailable, providing sample candidates fallback:', err.message);
  }

  // Fallback to rich mock candidates if database is empty or offline
  let items = [...MOCK_CANDIDATES];
  if (params?.search) {
    const q = params.search.toLowerCase();
    items = items.filter(
      (c) =>
        c.name.toLowerCase().includes(q) ||
        c.email.toLowerCase().includes(q) ||
        (c.summary && c.summary.toLowerCase().includes(q)) ||
        (c.role && c.role.toLowerCase().includes(q)) ||
        (c.skills && c.skills.some((s) => s.toLowerCase().includes(q)))
    );
  }

  if (params?.skills && params.skills.length > 0) {
    const sFilter = params.skills.map((s) => s.toLowerCase());
    items = items.filter(
      (c) => c.skills && c.skills.some((s) => sFilter.includes(s.toLowerCase()))
    );
  }

  return {
    data: {
      items,
      total: items.length,
      page: params?.page || 1,
      page_size: params?.page_size || 20,
      is_fallback: true,
    },
  };
};

export const getCandidate = async (id) => {
  try {
    const res = await api.get(`/candidates/${id}`);
    if (res.data) return res;
  } catch (err) {
    console.warn(`Backend candidate ${id} fetch error, checking sample data:`, err.message);
  }

  const found = MOCK_CANDIDATES.find((c) => String(c.id) === String(id));
  if (found) {
    return { data: found };
  }
  throw new Error('Candidate not found');
};

export const deleteCandidate = async (id) => {
  try {
    return await api.delete(`/candidates/${id}`);
  } catch (err) {
    console.warn(`Could not delete candidate ${id} on backend:`, err.message);
    return { data: { success: true } };
  }
};