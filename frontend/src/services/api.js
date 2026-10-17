import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  headers: { 'X-API-Key': import.meta.env.VITE_API_KEY || 'dev-api-key' },
  timeout: 30000, // 30 seconds default timeout to prevent stalled requests
});
// Request interceptor to attach JWT Bearer token if logged in
api.interceptors.request.use((config) => {
  try {
    const session = localStorage.getItem('hireflow_auth_session');
    if (session) {
      const parsed = JSON.parse(session);
      if (parsed?.token) {
        config.headers.Authorization = `Bearer ${parsed.token}`;
      }
    }
  } catch (e) {
    // Ignore storage parse issues
  }
  return config;
});

api.interceptors.response.use(
  r => r,
  err => {
    console.error('API error:', err.response?.data || err.message);
    return Promise.reject(err);
  }
);

export default api;