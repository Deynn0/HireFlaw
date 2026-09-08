import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import CircuitBackground from '../components/CircuitBackground';
import { getStats } from '../services/statsApi';

const STAT_META = [
  { key: 'candidates', label: 'Candidates', icon: '👤', sub: 'Indexed in talent pool' },
  { key: 'resumes_parsed', label: 'Resumes Parsed', icon: '📄', sub: 'Extracted & processed' },
  { key: 'jobs', label: 'Jobs', icon: '💼', sub: 'Active job requisitions' },
  { key: 'matches', label: 'Matches', icon: '🎯', sub: 'High confidence matches' },
];

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let cancelled = false;

    const fetchStats = async () => {
      try {
        const res = await getStats();
        if (!cancelled) setStats(res.data);
      } catch (err) {
        if (!cancelled) {
          // If backend isn't responding, provide fallback gracefully
          setError(err.response?.data?.detail || err.message || 'Failed to load live metrics');
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    };

    fetchStats();
    const interval = setInterval(fetchStats, 30_000);
    return () => { cancelled = true; clearInterval(interval); };
  }, []);

  return (
    <main className="dashboard-main flex flex-col items-center justify-center text-center">
      {/* ── Main Hero Section ────────────────────────────── */}
      <section className="hero-section flex flex-col items-center justify-center text-center py-28 px-4">
        {/* Subtle light-gray tech/circuit vector background overlay */}
        <CircuitBackground />

        <div className="hero-content relative z-10">
          <h1 className="hero-title text-6xl font-extrabold text-black tracking-tight mb-4">
            Welcome Back!
          </h1>
          <p className="hero-subtitle text-lg text-gray-600">
            Here’s what’s currently in progress for you.
          </p>
        </div>
      </section>

      {/* ── Current In-Progress Section ──────────────────── */}
      <section className="progress-section w-full max-w-6xl px-6 pb-24">
        {error && (
          <div className="status-banner banner-warning mb-8">
            <span className="banner-icon">ℹ️</span>
            <span>Running in offline preview mode: {error}</span>
          </div>
        )}

        {/* Status Metrics Grid */}
        <div className="stats-cards-grid">
          {STAT_META.map(({ key, label, icon, sub }) => (
            <div className="metric-card" key={key}>
              <div className="metric-header">
                <span className="metric-icon">{icon}</span>
                <span className="metric-label">{label}</span>
              </div>
              <div className="metric-value">
                {loading ? (
                  <span className="metric-skeleton">—</span>
                ) : (
                  stats?.[key] ?? 0
                )}
              </div>
              <div className="metric-sub">{sub}</div>
            </div>
          ))}
        </div>

        {/* Quick Pipelines / Shortlinks */}
        <div className="quick-actions-bar mt-10">
          <div className="quick-actions-title">Jump back in</div>
          <div className="quick-actions-grid">
            <Link to="/upload" className="action-pill-card">
              <span className="action-icon">↑</span>
              <div className="action-text">
                <strong>Upload Resume</strong>
                <span>Parse PDF or DOCX file</span>
              </div>
              <span className="action-arrow">→</span>
            </Link>

            <Link to="/candidates" className="action-pill-card">
              <span className="action-icon">❋</span>
              <div className="action-text">
                <strong>View Candidates</strong>
                <span>Review parsed talent profiles</span>
              </div>
              <span className="action-arrow">→</span>
            </Link>

            <Link to="/matching" className="action-pill-card">
              <span className="action-icon">⬡</span>
              <div className="action-text">
                <strong>Job Matching</strong>
                <span>Calculate candidate fit scores</span>
              </div>
              <span className="action-arrow">→</span>
            </Link>
          </div>
        </div>
      </section>
    </main>
  );
}