import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Users,
  FileText,
  Briefcase,
  Target,
  UploadCloud,
  Sparkles,
  ArrowRight,
  Layers,
  FileUp,
  Cpu,
  Activity,
  CheckCircle2,
} from 'lucide-react';
import { getStats } from '../services/statsApi';

const STAT_META = [
  { key: 'candidates', label: 'Candidates', icon: Users, sub: 'Indexed in talent pool' },
  { key: 'resumes_parsed', label: 'Resumes Parsed', icon: FileText, sub: 'Extracted & processed' },
  { key: 'jobs', label: 'Jobs', icon: Briefcase, sub: 'Active job requisitions' },
  { key: 'matches', label: 'Matches', icon: Target, sub: 'High confidence matches' },
];

const CAPABILITY_PILLARS = [
  {
    icon: FileUp,
    badge: 'FastAPI + spaCy',
    name: 'AI Resume Parser',
    desc: 'Ingest PDF, DOCX, or text files to extract structured contact info, education, categorized technical skills, and career trajectory.',
    link: '/upload',
    cta: 'Upload Resume',
  },
  {
    icon: Sparkles,
    badge: 'Vector Embeddings',
    name: '4D Semantic Matcher',
    desc: 'Compare candidate qualifications against requisitions with skill gap breakdown, seniority weighting, and instant multi-candidate ranking.',
    link: '/matching',
    cta: 'Run Matching',
  },
  {
    icon: Users,
    badge: 'Live Talent Pool',
    name: 'Indexed Candidate Pool',
    desc: 'Explore enriched talent profiles, execute multi-select skill filtering, and inspect structured entity extraction with full metadata.',
    link: '/candidates',
    cta: 'Browse Talent',
  },
  {
    icon: Layers,
    badge: 'Taxonomy Graph',
    name: 'Hierarchical Taxonomy',
    desc: 'Ontology engine organizing technical skills across Frontend, Backend, Cloud & DevOps, Machine Learning, and Data Science domains.',
    link: '/skills',
    cta: 'Explore Skills',
  },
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
    return () => {
      cancelled = true;
      clearInterval(interval);
    };
  }, []);

  return (
    <main className="dashboard-main flex flex-col items-center justify-center text-center">
      {/* ── Main Hero Section ────────────────────────────── */}
      <section className="hero-section">
        {/* Headline */}
        <h1 className="dash-hero-title">
          Intelligent Resume Parsing <br />
          <span className="dash-hero-highlight">&amp; Semantic Job Matching</span>
        </h1>

        {/* Subtitle */}
        <p className="dash-hero-subtitle">
          Extract structured candidate profiles, analyze competency alignment, and compute
          multi-dimensional semantic compatibility vectors in real time.
        </p>

        {/* Hero Actions (Black, White, Blue only) */}
        <div className="dash-hero-actions">
          <Link to="/upload" className="dash-btn-primary">
            <UploadCloud size={16} />
            <span>Upload Resume</span>
            <ArrowRight size={14} />
          </Link>

          <Link to="/matching" className="dash-btn-secondary">
            <Sparkles size={16} />
            <span>Run Job Matching</span>
          </Link>

          <Link to="/candidates" className="dash-btn-outline">
            <Users size={16} />
            <span>Candidate Pool</span>
          </Link>
        </div>
      </section>

      {/* ── Dashboard Metrics & In-Progress Deck ────────── */}
      <section className="progress-section">
        {error && (
          <div className="status-banner banner-warning mb-8">
            <Activity size={15} className="text-blue-600 mr-1" />
            <span>Preview Mode: {error}</span>
          </div>
        )}

        {/* Status Metrics Grid */}
        <div className="stats-cards-grid">
          {STAT_META.map(({ key, label, icon: Icon, sub }) => (
            <div className="dash-metric-card" key={key}>
              <div className="dash-metric-top">
                <span className="dash-metric-label">{label}</span>
                <div className="dash-metric-icon-wrap">
                  <Icon size={18} />
                </div>
              </div>
              <div className="dash-metric-value">
                {loading ? <span className="metric-skeleton">—</span> : (stats?.[key] ?? 0)}
              </div>
              <div className="dash-metric-sub">{sub}</div>
            </div>
          ))}
        </div>

        {/* ── Interactive Capabilities Grid (4 Pillars) ────── */}
        <div className="dash-features-section">
          <div className="dash-features-header">
            <h2 className="dash-features-title">
              <Cpu size={20} className="text-blue-600" />
              <span>Core Platform Capabilities</span>
            </h2>
          </div>

          <div className="dash-features-grid">
            {CAPABILITY_PILLARS.map((pillar) => {
              const PillarIcon = pillar.icon;
              return (
                <Link to={pillar.link} className="dash-feature-card" key={pillar.name}>
                  <div className="dash-feature-top">
                    <div className="dash-feature-icon">
                      <PillarIcon size={20} />
                    </div>
                    <span className="dash-feature-badge">{pillar.badge}</span>
                  </div>
                  <h3 className="dash-feature-name">{pillar.name}</h3>
                  <p className="dash-feature-desc">{pillar.desc}</p>
                  <div className="dash-feature-link">
                    <span>{pillar.cta}</span>
                    <ArrowRight size={14} />
                  </div>
                </Link>
              );
            })}
          </div>
        </div>

        {/* ── System Telemetry Ribbon ───────────────────────── */}
        <div className="dash-telemetry-ribbon">
          <div className="dash-telemetry-item">
            <span className="dash-pulse-dot" />
            <span>
              API Gateway: <strong>Operational</strong>
            </span>
          </div>
          <div className="dash-telemetry-item">
            <CheckCircle2 size={15} className="text-blue-600" />
            <span>
              Parsing Engine: <strong>spaCy &amp; RegEx NER</strong>
            </span>
          </div>
          <div className="dash-telemetry-item">
            <Activity size={15} className="text-blue-600" />
            <span>
              Semantic Model: <strong>384-D All-MiniLM</strong>
            </span>
          </div>
          <div className="dash-telemetry-item">
            <Cpu size={15} className="text-blue-600" />
            <span>
              Worker Queue: <strong>Celery &amp; Redis Ready</strong>
            </span>
          </div>
        </div>
      </section>
    </main>
  );
}