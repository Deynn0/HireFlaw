import React from 'react';
import { Link } from 'react-router-dom';

export default function Footer() {
  return (
    <footer className="clerk-footer" id="clerk-footer">
      {/* Top subtle border line with gradient fade */}
      <div className="clerk-footer-border-top" />

      <div className="clerk-footer-container">
        <div className="clerk-footer-grid">
          {/* Brand Column */}
          <div className="clerk-footer-col clerk-footer-brand">
            <Link to="/" className="clerk-footer-logo">
              HireFlow
            </Link>
            <p className="clerk-footer-tagline">
              Modern AI-powered talent intelligence and resume parsing platform.
            </p>
          </div>

          {/* Product Links */}
          <div className="clerk-footer-col">
            <div className="clerk-footer-heading">Platform</div>
            <ul className="clerk-footer-links">
              <li><Link to="/">Dashboard</Link></li>
              <li><Link to="/upload">Upload Resume</Link></li>
              <li><Link to="/candidates">Candidates Directory</Link></li>
              <li><Link to="/matching">Job Matching</Link></li>
            </ul>
          </div>

          {/* Resources Links */}
          <div className="clerk-footer-col">
            <div className="clerk-footer-heading">Resources</div>
            <ul className="clerk-footer-links">
              <li><Link to="/skills">Skill Taxonomy</Link></li>
              <li><Link to="/jobs">Processing Pipeline</Link></li>
              <li><a href="#api" onClick={(e) => e.preventDefault()}>API Documentation</a></li>
              <li><a href="#status" onClick={(e) => e.preventDefault()}>System Status</a></li>
            </ul>
          </div>

          {/* Company Links */}
          <div className="clerk-footer-col">
            <div className="clerk-footer-heading">Company</div>
            <ul className="clerk-footer-links">
              <li><a href="#about" onClick={(e) => e.preventDefault()}>About HireFlow</a></li>
              <li><a href="#careers" onClick={(e) => e.preventDefault()}>Careers</a></li>
              <li><a href="#privacy" onClick={(e) => e.preventDefault()}>Privacy Policy</a></li>
              <li><a href="#terms" onClick={(e) => e.preventDefault()}>Terms of Service</a></li>
            </ul>
          </div>
        </div>

        {/* Bottom Bar */}
        <div className="clerk-footer-bottom">
          <p>© {new Date().getFullYear()} HireFlow, Inc. All rights reserved.</p>
          <div className="clerk-footer-legal">
            <span>Built for Modern Talent Teams</span>
          </div>
        </div>
      </div>
    </footer>
  );
}
