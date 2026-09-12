import React, { useState, useRef, useEffect } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { User, LogOut, Shield, ChevronDown, Check } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const NAV_ITEMS = [
  {
    key: 'dashboard',
    label: 'DashBoard',
    path: '/',
    children: [
      { label: 'Overview', path: '/' },
      { label: 'Metrics & Stats', path: '/' },
    ],
  },
  {
    key: 'upload',
    label: 'uploadResume',
    path: '/upload',
    children: [
      { label: 'Upload New Resume', path: '/upload' },
      { label: 'Batch Processing', path: '/upload' },
    ],
  },
  {
    key: 'candidates',
    label: 'candidates',
    path: '/candidates',
    children: [
      { label: 'Candidate Directory', path: '/candidates' },
      { label: 'Talent Pipeline', path: '/candidates' },
    ],
  },
  {
    key: 'matching',
    label: 'jobMatching',
    path: '/matching',
    children: [
      { label: 'Match Resumes to Jobs', path: '/matching' },
      { label: 'Fit Score Engine', path: '/matching' },
    ],
  },
  {
    key: 'skills',
    label: 'skill Taxonomy',
    path: '/skills',
    children: [
      { label: 'Taxonomy Hierarchy', path: '/skills' },
      { label: 'Skill Normalization', path: '/skills' },
    ],
  },
  {
    key: 'jobs',
    label: 'processing jobs',
    path: '/jobs',
    children: [
      { label: 'Active Pipeline Jobs', path: '/jobs' },
      { label: 'Parsing Logs & History', path: '/jobs' },
    ],
  },
];

export default function Navbar() {
  const [openDropdown, setOpenDropdown] = useState(null);
  const [userDropdownOpen, setUserDropdownOpen] = useState(false);
  const location = useLocation();
  const navigate = useNavigate();
  const navRef = useRef(null);
  const { user, isAuthenticated, logout, quickDemoLogin } = useAuth();

  // Close dropdown on outside click
  useEffect(() => {
    function handleClickOutside(event) {
      if (navRef.current && !navRef.current.contains(event.target)) {
        setOpenDropdown(null);
        setUserDropdownOpen(false);
      }
    }
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Close dropdown on route change
  useEffect(() => {
    setOpenDropdown(null);
    setUserDropdownOpen(false);
  }, [location.pathname]);

  const handleDropdownToggle = (key) => {
    setOpenDropdown((prev) => (prev === key ? null : key));
  };

  const handleLogout = () => {
    logout();
    setUserDropdownOpen(false);
    navigate('/login');
  };

  const getInitials = (name) => {
    if (!name) return 'U';
    return name
      .split(' ')
      .map((part) => part[0])
      .join('')
      .toUpperCase()
      .slice(0, 2);
  };

  return (
    <header className="clerk-header-sticky" ref={navRef}>
      <div className="clerk-header-shell">
        <div className="clerk-navbar">
          {/* Left section: Logo + divider + Nav Links grouped together */}
          <div className="clerk-nav-left-group">
            {/* Logo */}
            <div className="clerk-brand">
              <Link to="/" className="clerk-logo">
                HireFlow
              </Link>
            </div>

            {/* Vertical divider right after logo, matching Clerk */}
            <div className="clerk-logo-divider" aria-hidden="true" />

            {/* Navigation items placed adjacent to logo */}
            <nav className="clerk-nav" aria-label="Main Navigation">
              {NAV_ITEMS.map((item) => {
                const isActive = location.pathname === item.path;
                const isOpen = openDropdown === item.key;

                return (
                  <div 
                    key={item.key} 
                    className="clerk-nav-item"
                    onMouseEnter={() => setOpenDropdown(item.key)}
                    onMouseLeave={() => setOpenDropdown(null)}
                  >
                    <button
                      type="button"
                      className={`clerk-nav-btn ${isActive ? 'active' : ''}`}
                      onClick={() => handleDropdownToggle(item.key)}
                      aria-expanded={isOpen}
                    >
                      <Link to={item.path} className="clerk-nav-link" onClick={(e) => e.stopPropagation()}>
                        {item.label}
                      </Link>
                      <svg
                        aria-hidden="true"
                        viewBox="0 0 8 4"
                        fill="none"
                        stroke="currentColor"
                        strokeWidth="1.2"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        className={`clerk-chevron ${isOpen ? 'rotate' : ''}`}
                      >
                        <path d="M 7.04 0.604 L 4.537 3.107 C 4.240 3.404 3.759 3.404 3.463 3.107 L 0.96 0.604" />
                      </svg>
                    </button>

                    {isOpen && (
                      <div className="clerk-dropdown-panel">
                        <div className="clerk-dropdown-inner">
                          {item.children.map((child, idx) => (
                            <Link
                              key={idx}
                              to={child.path}
                              className="clerk-dropdown-link"
                              onClick={() => setOpenDropdown(null)}
                            >
                              {child.label}
                            </Link>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                );
              })}
            </nav>
          </div>

          {/* Right Auth Section */}
          <div className="clerk-auth-cluster">
            {isAuthenticated && user ? (
              <div className="relative">
                <button
                  type="button"
                  className="clerk-user-avatar-btn"
                  onClick={() => setUserDropdownOpen(!userDropdownOpen)}
                  aria-expanded={userDropdownOpen}
                >
                  <div className="clerk-user-avatar-circle">
                    {getInitials(user.name)}
                  </div>
                  <span className="clerk-user-name-text">{user.name}</span>
                  <span className="clerk-user-role-badge">{user.role || 'Member'}</span>
                  <ChevronDown className={`w-3.5 h-3.5 text-zinc-500 transition-transform ${userDropdownOpen ? 'rotate-180' : ''}`} />
                </button>

                {userDropdownOpen && (
                  <div className="clerk-user-dropdown-panel">
                    <div className="clerk-user-dropdown-header">
                      <div className="font-semibold text-zinc-900 text-sm">{user.name}</div>
                      <div className="text-xs text-zinc-500 truncate">{user.email}</div>
                    </div>

                    <div className="clerk-user-dropdown-divider" />

                    <div className="px-3 py-1.5 text-[11px] font-semibold text-zinc-400 uppercase tracking-wider">
                      Role & Workspace
                    </div>
                    <button
                      type="button"
                      className={`clerk-user-dropdown-item ${user.role === 'Recruiter' ? 'active' : ''}`}
                      onClick={() => quickDemoLogin('recruiter')}
                    >
                      <User className="w-3.5 h-3.5 mr-2 text-blue-600" />
                      <span>Technical Recruiter</span>
                      {user.role === 'Recruiter' && <Check className="w-3.5 h-3.5 ml-auto text-blue-600" />}
                    </button>
                    <button
                      type="button"
                      className={`clerk-user-dropdown-item ${user.role === 'Admin' ? 'active' : ''}`}
                      onClick={() => quickDemoLogin('admin')}
                    >
                      <Shield className="w-3.5 h-3.5 mr-2 text-indigo-600" />
                      <span>Administrator</span>
                      {user.role === 'Admin' && <Check className="w-3.5 h-3.5 ml-auto text-indigo-600" />}
                    </button>

                    <div className="clerk-user-dropdown-divider" />

                    <button
                      type="button"
                      className="clerk-user-dropdown-item text-red-600 hover:text-red-700 hover:bg-red-50"
                      onClick={handleLogout}
                    >
                      <LogOut className="w-3.5 h-3.5 mr-2 text-red-500" />
                      <span>Sign Out</span>
                    </button>
                  </div>
                )}
              </div>
            ) : (
              <>
                <Link to="/login" className="clerk-signin-btn">
                  Sign In
                </Link>

                <span className="clerk-auth-divider" aria-hidden="true" />

                <Link to="/signup" className="clerk-signup-btn">
                  Sign up
                </Link>
              </>
            )}
          </div>
        </div>
      </div>
    </header>
  );
}