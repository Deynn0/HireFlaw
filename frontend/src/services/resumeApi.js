import api from './api';

export const uploadResume = (file, webhookUrl, priority) => {
  const fd = new FormData();
  fd.append('file', file);
  if (webhookUrl) fd.append('webhook_url', webhookUrl);
  if (priority) fd.append('priority', priority);
  return api.post('/parse', fd);
};

export const getParseStatus = (jobId) => api.get(`/parse/${jobId}`);

export const listParseJobs = () => api.get('/parse');

export const deleteParseJob = (jobId) => api.delete(`/parse/${jobId}`);

export const uploadBatch = (files) => {
  const fd = new FormData();
  files.forEach(f => fd.append('files', f));
  return api.post('/batch', fd);
};