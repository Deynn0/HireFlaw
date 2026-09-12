import React, { createContext, useContext, useState, useEffect } from 'react';
import authApi from '../services/authApi';

const AuthContext = createContext(null);

const STORAGE_KEY = 'hireflow_auth_session';

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  // Restore session from localStorage on initial load
  useEffect(() => {
    try {
      const stored = localStorage.getItem(STORAGE_KEY);
      if (stored) {
        const parsed = JSON.parse(stored);
        if (parsed?.token && parsed?.user) {
          setUser(parsed.user);
          setToken(parsed.token);
        }
      }
    } catch (err) {
      console.error('Failed to parse stored auth session:', err);
      localStorage.removeItem(STORAGE_KEY);
    } finally {
      setIsLoading(false);
    }
  }, []);

  const saveSession = (authData, rememberMe = true) => {
    setUser(authData.user);
    setToken(authData.token);
    if (rememberMe) {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(authData));
    }
  };

  const login = async ({ email, password, rememberMe = true }) => {
    setIsLoading(true);
    try {
      const result = await authApi.login({ email, password, rememberMe });
      saveSession(result, rememberMe);
      return { success: true, user: result.user };
    } catch (err) {
      const msg = err.response?.data?.detail || err.message || 'Login failed';
      return { success: false, error: msg };
    } finally {
      setIsLoading(false);
    }
  };

  const signup = async ({ name, email, password, role = 'Recruiter' }) => {
    setIsLoading(true);
    try {
      const result = await authApi.signup({ name, email, password, role });
      saveSession(result, true);
      return { success: true, user: result.user };
    } catch (err) {
      const msg = err.response?.data?.detail || err.message || 'Signup failed';
      return { success: false, error: msg };
    } finally {
      setIsLoading(false);
    }
  };

  const loginWithGoogle = async (userData = null) => {
    setIsLoading(true);
    try {
      const result = await authApi.googleLogin(userData);
      saveSession(result, true);
      return { success: true, user: result.user };
    } catch (err) {
      const msg = err.response?.data?.detail || err.message || 'Google sign-in failed';
      return { success: false, error: msg };
    } finally {
      setIsLoading(false);
    }
  };

  const logout = () => {
    setUser(null);
    setToken(null);
    localStorage.removeItem(STORAGE_KEY);
  };

  const quickDemoLogin = async (role = 'recruiter') => {
    if (role === 'admin') {
      return login({
        email: 'admin@hireflow.ai',
        password: 'DemoAdmin123!',
        rememberMe: true,
      });
    }
    return login({
      email: 'recruiter@hireflow.ai',
      password: 'DemoRecruiter123!',
      rememberMe: true,
    });
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isAuthenticated: !!user,
        isLoading,
        login,
        signup,
        logout,
        quickDemoLogin,
        loginWithGoogle,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return ctx;
};

export default AuthContext;
