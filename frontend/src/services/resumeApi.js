import api from './api';

export const uploadResume = (file, webhookUrl, priority) => {
  const fd = new FormData();
  fd.append('file', file);
  if (webhookUrl) fd.append('webhook_url', webhookUrl);
  if (priority) fd.append('priority', priority);
  return api.post('/parse', fd, { headers: { 'Content-Type': 'multipart/form-data' } });
};

export const getParseStatus = (jobId) => api.get(/parse/);

export const uploadBatch = (files) => {
  const fd = new FormData();
  files.forEach(f => fd.append('files', f));
  return api.post('/batch', fd, { headers: { 'Content-Type': 'multipart/form-data' } });
};