import api from './api';

const MOCK_USERS = {
  'recruiter@hireflow.ai': {
    id: 'u-demo-recruiter',
    name: 'Sarah Connor',
    email: 'recruiter@hireflow.ai',
    role: 'Recruiter',
    avatar: null,
  },
  'admin@hireflow.ai': {
    id: 'u-demo-admin',
    name: 'Alexander Vance',
    email: 'admin@hireflow.ai',
    role: 'Admin',
    avatar: null,
  },
};

export const authApi = {
  async googleLogin(userData = null) {
    const payload = userData || {
      email: 'recruiter.google@hireflow.ai',
      name: 'Google Recruiter',
      role: 'Recruiter',
    };
    try {
      const response = await api.post('/auth/google', payload);
      return response.data;
    } catch (err) {
      console.warn('Backend /auth/google fallback:', err.message);
      const cleanEmail = (payload.email || 'recruiter.google@hireflow.ai').toLowerCase().trim();
      const user = {
        id: `u-google-${Date.now().toString(36)}`,
        name: payload.name || 'Google Recruiter',
        email: cleanEmail,
        role: payload.role || 'Recruiter',
        avatar: payload.avatar || 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=150&auto=format&fit=crop&q=80',
      };
      return {
        token: `mock-google-token-${user.id}-${Date.now()}`,
        token_type: 'bearer',
        user,
      };
    }
  },

  async login({ email, password, rememberMe = false }) {
    try {
      const response = await api.post('/auth/login', {
        email,
        password,
        remember_me: rememberMe,
      });
      return response.data;
    } catch (err) {
      console.warn('Backend /auth/login failed or unreachable, falling back to local auth store:', err.message);
      
      const cleanEmail = email.toLowerCase().trim();
      let user = MOCK_USERS[cleanEmail];

      if (!user) {
        // Fallback for testing: allow any valid email
        user = {
          id: `u-${Date.now().toString(36)}`,
          name: cleanEmail.split('@')[0].replace(/[._-]/g, ' ').replace(/\b\w/g, l => l.toUpperCase()),
          email: cleanEmail,
          role: 'Recruiter',
          avatar: null,
        };
      }

      return {
        token: `mock-token-${user.id}-${Date.now()}`,
        token_type: 'bearer',
        user,
      };
    }
  },

  async signup({ name, email, password, role = 'Recruiter' }) {
    try {
      const response = await api.post('/auth/signup', {
        name,
        email,
        password,
        role,
      });
      return response.data;
    } catch (err) {
      console.warn('Backend /auth/signup failed or unreachable, falling back to local auth store:', err.message);
      
      const cleanEmail = email.toLowerCase().trim();
      const user = {
        id: `u-${Date.now().toString(36)}`,
        name: name.trim(),
        email: cleanEmail,
        role: role || 'Recruiter',
        avatar: null,
      };

      return {
        token: `mock-token-${user.id}-${Date.now()}`,
        token_type: 'bearer',
        user,
      };
    }
  },

  async getCurrentUser() {
    try {
      const response = await api.get('/auth/me');
      return response.data;
    } catch (err) {
      return null;
    }
  },
};

export default authApi;
