import api from './api';

export const listSkills = (params) => api.get('/skills', { params });
export const getSkill = (id) => api.get(`/skills/${id}`);