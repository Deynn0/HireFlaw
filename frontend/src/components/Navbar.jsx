import React, { useState, useRef, useEffect } from 'react';
import { Link, useLocation } from 'react-router-dom';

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
  const location = useLocation();
  const navRef = useRef(null);

  // Close dropdown on outside click
  useEffect(() => {
    function handleClickOutside(event) {
      if (navRef.current && !navRef.current.contains(event.target)) {
        setOpenDropdown(null);
      }
    }
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Close dropdown on route change
  useEffect(() => {
    setOpenDropdown(null);
  }, [location.pathname]);

  const handleDropdownToggle = (key) => {
    setOpenDropdown((prev) => (prev === key ? null : key));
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

          {/* Right Auth Section with visible divider line */}
          <div className="clerk-auth-cluster">
            <button 
              type="button" 
              className="clerk-signin-btn"
              onClick={() => alert('Sign In dialog')}
            >
              Sign In
            </button>

            {/* Distinct vertical divider line between Sign In and Sign up */}
            <span className="clerk-auth-divider" aria-hidden="true" />

            <button 
              type="button" 
              className="clerk-signup-btn"
              onClick={() => alert('Sign Up dialog')}
            >
              Sign up
            </button>
          </div>
        </div>
      </div>
    </header>
  );
}