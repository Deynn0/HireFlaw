import React, { useState, useMemo } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { 
  User, 
  Mail, 
  Lock, 
  Eye, 
  EyeOff, 
  ArrowRight, 
  Sparkles, 
  Briefcase, 
  Check, 
  AlertCircle, 
  CheckCircle2 
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useApp } from '../context/AppContext';

const ROLES = [
  { id: 'Recruiter', label: 'Technical Recruiter' },
  { id: 'Hiring Manager', label: 'Hiring Manager' },
  { id: 'Talent Lead', label: 'Head of Talent / HR' },
  { id: 'Admin', label: 'Workspace Administrator' },
];

export default function Signup() {
  const navigate = useNavigate();
  const { signup, loginWithGoogle, isAuthenticated, user } = useAuth();
  const { addNotification } = useApp() || {};

  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [role, setRole] = useState('Recruiter');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [agreeTerms, setAgreeTerms] = useState(true);
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  // If already logged in
  if (isAuthenticated && user) {
    return (
      <div className="clerk-auth-container">
        <div className="clerk-auth-card clerk-auth-card-wide text-center">
          <div className="clerk-auth-success-icon">
            <CheckCircle2 className="w-12 h-12 text-emerald-500" />
          </div>
          <h2 className="clerk-auth-title">You already have an active session</h2>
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

  // Password strength calculation
  const passwordStrength = useMemo(() => {
    if (!password) return { score: 0, label: '', color: '' };
    let score = 0;
    if (password.length >= 8) score += 1;
    if (/[A-Z]/.test(password)) score += 1;
    if (/[0-9]/.test(password)) score += 1;
    if (/[^A-Za-z0-9]/.test(password)) score += 1;

    if (score <= 1) return { score: 25, label: 'Weak', color: '#ef4444' };
    if (score === 2) return { score: 50, label: 'Fair', color: '#f59e0b' };
    if (score === 3) return { score: 75, label: 'Good', color: '#3b82f6' };
    return { score: 100, label: 'Strong', color: '#10b981' };
  }, [password]);

  const passwordsMatch = password && confirmPassword && password === confirmPassword;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);

    if (!name.trim()) {
      setError('Please provide your full name.');
      return;
    }
    if (!email.trim()) {
      setError('Please provide a valid work email address.');
      return;
    }
    if (password.length < 6) {
      setError('Password must be at least 6 characters long.');
      return;
    }
    if (password !== confirmPassword) {
      setError('Passwords do not match.');
      return;
    }
    if (!agreeTerms) {
      setError('Please accept the Terms of Service to continue.');
      return;
    }

    setIsLoading(true);
    const res = await signup({ name, email, password, role });
    setIsLoading(false);

    if (res.success) {
      if (addNotification) {
        addNotification(`Welcome to HireFlow, ${name}! Your account has been created.`, 'success');
      }
      navigate('/', { replace: true });
    } else {
      setError(res.error || 'Failed to create account. Please try again.');
    }
  };

  const handleGoogleSignIn = async () => {
    setError(null);
    if (addNotification) {
      addNotification('Signing up with Google...', 'info');
    }
    const res = await loginWithGoogle({
      name: 'Google Recruiter',
      email: `recruiter.google.${Date.now().toString(36)}@hireflow.ai`,
      role: role || 'Recruiter',
    });
    if (res.success) {
      if (addNotification) {
        addNotification(`Welcome to HireFlow AI! Signed up as ${res.user.name}`, 'success');
      }
      navigate('/dashboard', { replace: true });
    } else {
      setError(res.error || 'Google sign up failed');
    }
  };

  return (
    <div className="clerk-auth-container">
      {/* Background ambient decorative glow */}
      <div className="clerk-auth-glow" aria-hidden="true" />

      <div className="clerk-auth-card">
        {/* Header */}
        <div className="clerk-auth-header">
          <div className="clerk-auth-badge">
            <Sparkles className="w-3.5 h-3.5 text-blue-600" />
            <span>HireFlow Workspace</span>
          </div>
          <h1 className="clerk-auth-title">Create an account</h1>
          <p className="clerk-auth-subtitle">
            Get started with AI-driven talent acquisition and resume analysis
          </p>
        </div>

        {/* Social Auth Provider - Google */}
        <div className="clerk-social-grid">
          <button
            type="button"
            className="clerk-social-btn clerk-social-btn-google"
            onClick={handleGoogleSignIn}
            disabled={isLoading}
            id="google-signup-btn"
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
            <span>Sign up with Google</span>
          </button>
        </div>

        <div className="clerk-divider-row">
          <span className="clerk-divider-text">or sign up with email</span>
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
            <label className="clerk-field-label" htmlFor="signup-name">
              Full Name
            </label>
            <div className="clerk-input-wrapper">
              <User className="clerk-input-icon" />
              <input
                id="signup-name"
                type="text"
                className="clerk-text-input"
                placeholder="Jane Doe"
                value={name}
                onChange={(e) => setName(e.target.value)}
                autoComplete="name"
                required
              />
            </div>
          </div>

          <div className="clerk-field-group">
            <label className="clerk-field-label" htmlFor="signup-email">
              Work Email
            </label>
            <div className="clerk-input-wrapper">
              <Mail className="clerk-input-icon" />
              <input
                id="signup-email"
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
            <label className="clerk-field-label" htmlFor="signup-role">
              Primary Role
            </label>
            <div className="clerk-input-wrapper">
              <Briefcase className="clerk-input-icon" />
              <select
                id="signup-role"
                className="clerk-select-input"
                value={role}
                onChange={(e) => setRole(e.target.value)}
              >
                {ROLES.map((r) => (
                  <option key={r.id} value={r.id}>
                    {r.label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="clerk-field-group">
            <label className="clerk-field-label" htmlFor="signup-password">
              Password
            </label>
            <div className="clerk-input-wrapper">
              <Lock className="clerk-input-icon" />
              <input
                id="signup-password"
                type={showPassword ? 'text' : 'password'}
                className="clerk-text-input pr-10"
                placeholder="At least 6 characters"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                autoComplete="new-password"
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

            {/* Password Strength Meter */}
            {password && (
              <div className="clerk-strength-container">
                <div className="clerk-strength-bar-bg">
                  <div
                    className="clerk-strength-bar-fill"
                    style={{
                      width: `${passwordStrength.score}%`,
                      backgroundColor: passwordStrength.color,
                    }}
                  />
                </div>
                <div className="clerk-strength-text" style={{ color: passwordStrength.color }}>
                  {passwordStrength.label}
                </div>
              </div>
            )}
          </div>

          <div className="clerk-field-group">
            <label className="clerk-field-label" htmlFor="signup-confirm-password">
              Confirm Password
            </label>
            <div className="clerk-input-wrapper">
              <Lock className="clerk-input-icon" />
              <input
                id="signup-confirm-password"
                type={showConfirmPassword ? 'text' : 'password'}
                className="clerk-text-input pr-10"
                placeholder="Re-enter password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                autoComplete="new-password"
                required
              />
              <button
                type="button"
                className="clerk-password-toggle"
                onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                tabIndex={-1}
                aria-label={showConfirmPassword ? 'Hide password' : 'Show password'}
              >
                {showConfirmPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
              </button>
            </div>
            {confirmPassword && (
              <div className="mt-1 text-xs flex items-center gap-1">
                {passwordsMatch ? (
                  <span className="text-emerald-600 flex items-center gap-1 font-medium">
                    <Check className="w-3.5 h-3.5" /> Passwords match
                  </span>
                ) : (
                  <span className="text-red-500 flex items-center gap-1 font-medium">
                    <AlertCircle className="w-3.5 h-3.5" /> Passwords do not match
                  </span>
                )}
              </div>
            )}
          </div>

          <div className="clerk-checkbox-row">
            <label className="clerk-checkbox-label">
              <input
                type="checkbox"
                className="clerk-checkbox"
                checked={agreeTerms}
                onChange={(e) => setAgreeTerms(e.target.checked)}
              />
              <span className="text-xs text-zinc-600">
                I agree to the <span className="text-blue-600 underline cursor-pointer">Terms of Service</span> and <span className="text-blue-600 underline cursor-pointer">Privacy Policy</span>
              </span>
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
                <span>Create HireFlow Account</span>
                <ArrowRight className="w-4 h-4 ml-1.5" />
              </>
            )}
          </button>
        </form>

        {/* Footer switch */}
        <div className="clerk-auth-footer">
          <span>Already have an account?</span>{' '}
          <Link to="/login" className="clerk-footer-link">
            Sign in
          </Link>
        </div>
      </div>
    </div>
  );
}
