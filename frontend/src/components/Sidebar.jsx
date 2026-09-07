import React from 'react';
import { NavLink } from 'react-router-dom';

const links = [
  { to: '/', label: 'Dashboard', icon: '◉' },
  { to: '/upload', label: 'Upload Resume', icon: '↑' },
  { to: '/candidates', label: 'Candidates', icon: '❋' },
  { to: '/matching', label: 'Job Matching', icon: '⬡' },
  { to: '/skills', label: 'Skill Taxonomy', icon: '◈' },
  { to: '/jobs', label: 'Processing Jobs', icon: '⟳' },
];

export default function Sidebar() {
  return (
    <aside className="sidebar">
      {links.map(l => (
        <NavLink key={l.to} to={l.to} end={l.to === '/'} className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}>
          <span className="sidebar-icon">{l.icon}</span>
          <span>{l.label}</span>
        </NavLink>
      ))}
    </aside>
  );
}