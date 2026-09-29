import api from './api';

export const listSkills = (params) => api.get('/skills', { params });

export const getSkill = (id) => api.get(`/skills/${id}`);

export const getTaxonomyHierarchy = () => api.get('/skills/hierarchy');

export const getTaxonomyStats = () => api.get('/skills/stats');

export const matchSkill = (raw_skill) => api.post('/skills/match', { raw_skill });

export const listEmergingSkills = () => api.get('/skills/emerging');

export const approveEmergingSkill = (data) => api.post('/skills/emerging/approve', data);