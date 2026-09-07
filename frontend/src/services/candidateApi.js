import api from './api';

export const listCandidates = (params) => api.get('/candidates', { params });
export const getCandidate = (id) => api.get(`/candidates/${id}`);
export const deleteCandidate = (id) => api.delete(`/candidates/${id}`);