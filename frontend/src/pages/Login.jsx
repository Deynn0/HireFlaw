import React, { useState } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { 
  Mail, 
  Lock, 
  Eye, 
  EyeOff, 
  ArrowRight, 
  Sparkles, 
  ShieldCheck, 
  AlertCircle, 
  CheckCircle2, 
  Zap, 
  UserCheck 
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useApp } from '../context/AppContext';

export default function Login() {
  const navigate = useNavigate();
  const location = useLocation();
  const { login, quickDemoLogin, loginWithGoogle, isAuthenticated, user } = useAuth();
  const { addNotification } = useApp() || {};

  const from = location.state?.from?.pathname || '/';

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [rememberMe, setRememberMe] = useState(true);
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [showForgotModal, setShowForgotModal] = useState(false);
  const [forgotEmail, setForgotEmail] = useState('');
  const [forgotSubmitted, setForgotSubmitted] = useState(false);

  // If already logged in, show quick banner or redirect option
  if (isAuthenticated && user) {
    return (
      <div className="clerk-auth-container">
        <div className="clerk-auth-card clerk-auth-card-wide text-center">
          <div className="clerk-auth-success-icon">
            <CheckCircle2 className="w-12 h-12 text-emerald-500" />
          </div>
          <h2 className="clerk-auth-title">You're already signed in</h2>
          <p className="clerk-auth-subtitle">
            Signed in as <strong>{user.email}</strong> ({user.role})
          </p>
          <div className="clerk-auth-btn-row mt-6">
            <button
              type="button"
              className="clerk-primary-action-btn"
              onClick={() => navigate('/')}
            >
              Go to Dashboard <ArrowRight className="w-4 h-4 ml-1.5 inline" />
            </button>
          </div>
        </div>
      </div>
    );
  }

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);

    if (!email.trim() || !password) {
      setError('Please fill in both email and password.');
      return;
    }

    setIsLoading(true);
    const res = await login({ email, password, rememberMe });
    setIsLoading(false);

    if (res.success) {
      if (addNotification) {
        addNotification(`Welcome back, ${res.user.name}!`, 'success');
      }
      navigate(from, { replace: true });
    } else {
      setError(res.error || 'Failed to sign in. Please verify your credentials.');
    }
  };

  const handleDemoLogin = async (role) => {
    setIsLoading(true);
    setError(null);
    const res = await quickDemoLogin(role);
    setIsLoading(false);

    if (res.success) {
      if (addNotification) {
        addNotification(`Signed in as Demo ${res.user.role} (${res.user.name})`, 'success');
      }
      navigate(from, { replace: true });
    } else {
      setError(res.error || 'Demo login failed');
    }
  };

  const handleGoogleSignIn = async () => {
    setError(null);
    if (addNotification) {
      addNotification('Signing in with Google...', 'info');
    }
    const res = await loginWithGoogle({
      email: 'recruiter.google@hireflow.ai',
      name: 'Google Recruiter',
      role: 'Recruiter',
    });
    if (res.success) {
      if (addNotification) {
        addNotification(`Signed in as ${res.user.name} (${res.user.email})`, 'success');
      }
      navigate(from, { replace: true });
    } else {
      setError(res.error || 'Google sign-in failed');
    }
  };

  const handleForgotSubmit = (e) => {
    e.preventDefault();
    if (!forgotEmail) return;
    setForgotSubmitted(true);
    setTimeout(() => {
      setShowForgotModal(false);
      setForgotSubmitted(false);
      setForgotEmail('');
      if (addNotification) {
        addNotification('Password reset instructions sent to your email!', 'info');
      }
    }, 2000);
  };

  return (
    <div className="clerk-auth-container">
      {/* Background ambient decorative glow */}
      <div className="clerk-auth-glow" aria-hidden="true" />

      <div className="clerk-auth-card">
        {/* Header Badge */}
        <div className="clerk-auth-header">
          <div className="clerk-auth-badge">
            <Sparkles className="w-3.5 h-3.5 text-blue-600" />
            <span>HireFlow Identity</span>
          </div>
          <h1 className="clerk-auth-title">Welcome back</h1>
          <p className="clerk-auth-subtitle">
            Enter your credentials to access your talent workspace
          </p>
        </div>

        {/* 1-Click Quick Demo Sign In Box */}
        <div className="clerk-demo-pills-box">
          <div className="clerk-demo-pills-label">
            <Zap className="w-3.5 h-3.5 text-amber-500" />
            <span>Quick 1-Click Demo Login</span>
          </div>
          <div className="clerk-demo-pills-grid">
            <button
              type="button"
              className="clerk-demo-pill-btn"
              onClick={() => handleDemoLogin('recruiter')}
              disabled={isLoading}
              title="Sign in as Sarah Connor (Lead Recruiter)"
            >
              <UserCheck className="w-3.5 h-3.5 text-blue-600" />
              <span>Demo Recruiter</span>
            </button>
            <button
              type="button"
              className="clerk-demo-pill-btn"
              onClick={() => handleDemoLogin('admin')}
              disabled={isLoading}
              title="Sign in as Alexander Vance (Workspace Admin)"
            >
              <ShieldCheck className="w-3.5 h-3.5 text-indigo-600" />
              <span>Demo Admin</span>
            </button>
          </div>
        </div>

        {/* Social Auth Provider - Google */}
        <div className="clerk-social-grid">
          <button
            type="button"
            className="clerk-social-btn clerk-social-btn-google"
            onClick={handleGoogleSignIn}
            disabled={isLoading}
            id="google-signin-btn"
          >
            <svg className="w-4 h-4" viewBox="0 0 24 24">
              <path
                fill="#4285F4"
                d="M23.745 12.27c0-.7-.06-1.4-.19-2.07H12v4.51h6.6c-.29 1.52-1.14 2.82-2.4 3.68v3.05h3.88c2.27-2.09 3.66-5.17 3.66-9.17z"
              />
              <path
                fill="#34A853"
                d="M12 24c3.24 0 5.95-1.08 7.93-2.91l-3.88-3.05c-1.08.72-2.45 1.16-4.05 1.16-3.12 0-5.77-2.1-6.72-4.93H1.25v3.15C3.26 21.36 7.33 24 12 24z"
              />
              <path
                fill="#FBBC05"
                d="M5.28 14.27c-.25-.72-.38-1.49-.38-2.27s.13-1.55.38-2.27V6.58H1.25C.45 8.16 0 9.97 0 12s.45 3.84 1.25 5.42l4.03-3.15z"
              />
              <path
                fill="#EA4335"
                d="M12 4.75c1.77 0 3.35.61 4.6 1.8l3.42-3.42C17.95 1.19 15.24 0 12 0 7.33 0 3.26 2.64 1.25 6.58l4.03 3.15c.95-2.83 3.6-4.98 6.72-4.98z"
              />
            </svg>
            <span>Continue with Google</span>
          </button>
        </div>

        <div className="clerk-divider-row">
          <span className="clerk-divider-text">or continue with email</span>
        </div>

        {/* Error Alert */}
        {error && (
          <div className="clerk-alert-danger">
            <AlertCircle className="w-4 h-4 flex-shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {/* Form */}
        <form onSubmit={handleSubmit} className="clerk-auth-form" noValidate>
          <div className="clerk-field-group">
            <label className="clerk-field-label" htmlFor="login-email">
              Work Email
            </label>
            <div className="clerk-input-wrapper">
              <Mail className="clerk-input-icon" />
              <input
                id="login-email"
                type="email"
                className="clerk-text-input"
                placeholder="name@company.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                autoComplete="email"
                required
              />
            </div>
          </div>

          <div className="clerk-field-group">
            <div className="flex justify-between items-center mb-1">
              <label className="clerk-field-label" htmlFor="login-password">
                Password
              </label>
              <button
                type="button"
                className="clerk-forgot-link"
                onClick={() => setShowForgotModal(true)}
              >
                Forgot password?
              </button>
            </div>
            <div className="clerk-input-wrapper">
              <Lock className="clerk-input-icon" />
              <input
                id="login-password"
                type={showPassword ? 'text' : 'password'}
                className="clerk-text-input pr-10"
                placeholder="••••••••"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                autoComplete="current-password"
                required
              />
              <button
                type="button"
                className="clerk-password-toggle"
                onClick={() => setShowPassword(!showPassword)}
                tabIndex={-1}
                aria-label={showPassword ? 'Hide password' : 'Show password'}
              >
                {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
              </button>
            </div>
          </div>

          <div className="clerk-checkbox-row">
            <label className="clerk-checkbox-label">
              <input
                type="checkbox"
                className="clerk-checkbox"
                checked={rememberMe}
                onChange={(e) => setRememberMe(e.target.checked)}
              />
              <span>Remember me for 30 days</span>
            </label>
          </div>

          <button
            type="submit"
            className="clerk-submit-btn"
            disabled={isLoading}
          >
            {isLoading ? (
              <span className="clerk-btn-spinner" />
            ) : (
              <>
                <span>Sign in to HireFlow</span>
                <ArrowRight className="w-4 h-4 ml-1.5" />
              </>
            )}
          </button>
        </form>

        {/* Footer switch */}
        <div className="clerk-auth-footer">
          <span>Don't have an account?</span>{' '}
          <Link to="/signup" className="clerk-footer-link">
            Create account
          </Link>
        </div>
      </div>

      {/* Forgot Password Modal */}
      {showForgotModal && (
        <div className="clerk-modal-backdrop" onClick={() => setShowForgotModal(false)}>
          <div className="clerk-modal-box" onClick={(e) => e.stopPropagation()}>
            <h3 className="text-lg font-semibold text-zinc-900 mb-2">Reset your password</h3>
            <p className="text-xs text-zinc-600 mb-4">
              Enter your work email address and we'll send you a password reset link.
            </p>

            {forgotSubmitted ? (
              <div className="clerk-alert-success">
                <CheckCircle2 className="w-4 h-4" />
                <span>Password reset email dispatched!</span>
              </div>
            ) : (
              <form onSubmit={handleForgotSubmit}>
                <div className="clerk-field-group mb-4">
                  <div className="clerk-input-wrapper">
                    <Mail className="clerk-input-icon" />
                    <input
                      type="email"
                      className="clerk-text-input"
                      placeholder="name@company.com"
                      value={forgotEmail}
                      onChange={(e) => setForgotEmail(e.target.value)}
                      required
                      autoFocus
                    />
                  </div>
                </div>
                <div className="flex justify-end gap-2">
                  <button
                    type="button"
                    className="clerk-secondary-btn"
                    onClick={() => setShowForgotModal(false)}
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    className="clerk-submit-btn-sm"
                  >
                    Send Reset Link
                  </button>
                </div>
              </form>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
