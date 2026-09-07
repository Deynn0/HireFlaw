import React from 'react';
import { Link } from 'react-router-dom';

export default function Navbar() {
  return (
    <nav className="navbar">
      <Link to="/" className="navbar-brand">
        <span className="brand-icon">◈</span> ResumeParse
      </Link>
      <div className="navbar-actions">
        <span className="status-dot healthy" title="API healthy" />
      </div>
    </nav>
  );
}