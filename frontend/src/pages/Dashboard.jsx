import React, { useEffect, useState } from 'react';
import { getStats } from '../services/statsApi';

const STAT_META = [
  { key: 'candidates',    label: 'Candidates',    icon: '👤' },
  { key: 'resumes_parsed', label: 'Resumes Parsed', icon: '📄' },
  { key: 'jobs',          label: 'Jobs',           icon: '💼' },
  { key: 'matches',       label: 'Matches',        icon: '🎯' },
];

export default function Dashboard() {
  const [stats, setStats]     = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError]     = useState(null);

  useEffect(() => {
    let cancelled = false;

    const fetchStats = async () => {
      try {
        const res = await getStats();
        if (!cancelled) setStats(res.data);
      } catch (err) {
        if (!cancelled)
          setError(err.response?.data?.detail || err.message || 'Failed to load stats');
      } finally {
        if (!cancelled) setLoading(false);
      }
    };

    fetchStats();
    // Auto-refresh every 30 s so numbers stay live
    const interval = setInterval(fetchStats, 30_000);
    return () => { cancelled = true; clearInterval(interval); };
  }, []);

  return (
    <div className="page">
      <h1 className="page-title">Dashboard</h1>

      {error && (
        <div className="upload-status error" style={{ marginBottom: '1.5rem' }}>
          ⚠️ {error}
        </div>
      )}

      <div className="stats-grid">
        {STAT_META.map(({ key, label, icon }) => (
          <div className="stat-card" key={key}>
            <span className="stat-value">
              {loading ? (
                <span style={{ opacity: 0.4, fontSize: '1.2rem' }}>—</span>
              ) : (
                stats?.[key] ?? 0
              )}
            </span>
            <span className="stat-label">{icon} {label}</span>
          </div>
        ))}
      </div>

      {!loading && stats && Object.values(stats).every(v => v === 0) && (
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
          No data yet — upload a resume or create a job to get started.
        </p>
      )}
    </div>
  );
}