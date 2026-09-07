import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  headers: { 'X-API-Key': import.meta.env.VITE_API_KEY || 'dev-api-key' },
});

api.interceptors.response.use(
  r => r,
  err => {
    console.error('API error:', err.response?.data || err.message);
    return Promise.reject(err);
  }
);

export default api;