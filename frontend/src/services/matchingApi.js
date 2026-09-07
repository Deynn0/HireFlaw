import api from './api';

export const matchCandidateToJob = (payload) => api.post('/matching/match', payload);
export const rankCandidates = (payload) => api.post('/matching/rank', payload);