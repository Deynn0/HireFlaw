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
    <header className="header-wrapper" ref={navRef}>
      <div className="header-container px-8 py-4 border-b border-gray-100">
        {/* Left Logo */}
        <div className="header-logo-area">
          <Link to="/" className="header-logo text-xl font-bold">
            HireFlow
          </Link>
        </div>

        {/* Center Navigation Items */}
        <nav className="header-nav flex space-x-6 text-sm text-gray-700 font-medium" aria-label="Main Navigation">
          {NAV_ITEMS.map((item) => {
            const isActive = location.pathname === item.path;
            const isOpen = openDropdown === item.key;

            return (
              <div 
                key={item.key} 
                className="nav-dropdown-wrapper"
                onMouseEnter={() => setOpenDropdown(item.key)}
                onMouseLeave={() => setOpenDropdown(null)}
              >
                <button
                  type="button"
                  className={`nav-item-btn ${isActive ? 'nav-item-active' : ''}`}
                  onClick={() => handleDropdownToggle(item.key)}
                  aria-expanded={isOpen}
                >
                  <Link to={item.path} className="nav-item-link" onClick={(e) => e.stopPropagation()}>
                    {item.label}
                  </Link>
                  <span className={`dropdown-chevron ${isOpen ? 'rotate-180' : ''}`}>▾</span>
                </button>

                {isOpen && (
                  <div className="dropdown-menu">
                    <div className="dropdown-menu-inner">
                      {item.children.map((child, idx) => (
                        <Link
                          key={idx}
                          to={child.path}
                          className="dropdown-item"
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

        {/* Right Auth Section */}
        <div className="header-auth flex items-center space-x-4">
          <button 
            type="button" 
            className="auth-signin-btn text-sm font-medium hover:text-black"
            onClick={() => alert('Sign In dialog')}
          >
            Sign In
          </button>
          <button 
            type="button" 
            className="auth-signup-btn border border-gray-200 rounded-full px-4 py-1.5 text-sm font-medium"
            onClick={() => alert('Sign Up dialog')}
          >
            Sign up
          </button>
        </div>
      </div>
    </header>
  );
}