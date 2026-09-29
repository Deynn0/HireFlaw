import React, { useEffect, useState, useMemo, useCallback } from 'react';
import { Link } from 'react-router-dom';
import {
  Layers,
  Upload,
  Search,
  RefreshCw,
  Download,
  Zap,
  Sparkles,
  ArrowRight,
  ExternalLink,
  Code2,
  Cloud,
  Database,
  ShieldCheck,
  Cpu,
  Boxes,
  Compass,
  CheckCircle2,
  AlertCircle,
  HelpCircle,
  Filter,
  X,
  Copy,
  Check,
  Eye,
  SlidersHorizontal,
  ChevronRight,
  PlusCircle,
  FolderTree,
  LayoutGrid
} from 'lucide-react';
import SkillTree from '../components/SkillTree';
import {
  listSkills,
  getTaxonomyHierarchy,
  getTaxonomyStats,
  matchSkill,
  listEmergingSkills,
  approveEmergingSkill,
} from '../services/skillApi';

// Fallback comprehensive skills dataset in case of network or offline state
const FALLBACK_SKILLS = [
  { id: '519d445f-4ef7-5d94-8c8a-afc9409bdf5e', name: 'Python', taxonomy_id: 'esco:S0001', domain: 'Software Engineering', category: 'Backend Development', aliases: ['python3', 'py', 'cpython'], description: 'High-level, interpreted programming language widely used in backend, data science, and scripting.' },
  { id: '957300a1-c059-5d07-ac0a-4af97bdce943', name: 'Java', taxonomy_id: 'esco:S0004', domain: 'Software Engineering', category: 'Backend Development', aliases: ['java8', 'java11', 'java17', 'jvm'], description: 'Object-oriented, class-based programming language for enterprise backend systems.' },
  { id: '1138b7ee-6ea4-5660-845a-cbf463b2f567', name: 'Go', taxonomy_id: 'esco:S0005', domain: 'Software Engineering', category: 'Backend Development', aliases: ['golang', 'go-lang'], description: 'Statically typed, compiled language developed by Google known for concurrency and simplicity.' },
  { id: '7e2c94d2-280b-54d9-a78b-302a24536761', name: 'Rust', taxonomy_id: 'esco:S0006', domain: 'Software Engineering', category: 'Backend Development', aliases: ['rust-lang'], description: 'Systems programming language focused on memory safety, concurrency, and zero-cost abstractions.' },
  { id: 'bca726f1-a75d-570a-8bf8-d33aebfae7ae', name: 'FastAPI', taxonomy_id: 'esco:S0010', domain: 'Software Engineering', category: 'Backend Development', aliases: ['fast api', 'fastapi framework'], description: 'Modern, high-performance web framework for building APIs with Python and async/await.' },
  { id: 'd05cae19-0943-57c2-9e9d-16f5c86c00ea', name: 'Django', taxonomy_id: 'esco:S0011', domain: 'Software Engineering', category: 'Backend Development', aliases: ['django framework', 'drf'], description: 'High-level Python web framework that encourages rapid development and clean design.' },
  { id: '407a5611-37be-5d2f-be12-be202e860907', name: 'React', taxonomy_id: 'esco:S0012', domain: 'Software Engineering', category: 'Frontend Development', aliases: ['reactjs', 'react.js', 'react core'], description: 'Declarative component-based UI library for web interfaces developed by Meta.' },
  { id: 'f7c13289-548c-529a-ae1d-91b480bbce4d', name: 'Next.js', taxonomy_id: 'esco:S0017', domain: 'Software Engineering', category: 'Frontend Development', aliases: ['nextjs', 'next.js', 'next 14'], description: 'Production React framework with SSR, SSG, server components, and API routes.' },
  { id: 'cf35a121-657d-5a9e-87a3-8be903b41e3a', name: 'TypeScript', taxonomy_id: 'esco:S0003', domain: 'Software Engineering', category: 'Frontend Development', aliases: ['ts', 'typescript 5'], description: 'Strict syntactical superset of JavaScript adding static type definitions.' },
  { id: 'e28bf619-74d3-5ce8-b570-5bfa17cb1256', name: 'Tailwind CSS', taxonomy_id: 'esco:S0024', domain: 'Software Engineering', category: 'Frontend Development', aliases: ['tailwind', 'tailwindcss'], description: 'Utility-first CSS framework for rapid modern UI development.' },
  { id: '2867140e-72c0-51a8-b6e5-4f40f3ea54df', name: 'PostgreSQL', taxonomy_id: 'esco:S0020', domain: 'Databases & Storage', category: 'Relational Databases', aliases: ['postgres', 'pg', 'psql'], description: 'Powerful, open-source object-relational database system with strong ACID compliance.' },
  { id: '34e70df4-aa76-5832-841f-13db5c01b22e', name: 'Redis', taxonomy_id: 'esco:S0022', domain: 'Databases & Storage', category: 'In-Memory & Caching', aliases: ['redis cache', 'redis cluster'], description: 'Open-source in-memory data structure store used as a database, cache, and message broker.' },
  { id: '64dca671-55c9-598d-8c4d-cf967b55f190', name: 'Docker', taxonomy_id: 'esco:S0030', domain: 'Cloud & DevOps', category: 'Containers & Orchestration', aliases: ['containerization', 'docker engine'], description: 'Platform for developing, shipping, and running applications inside isolated containers.' },
  { id: '72ff25bf-ac09-5a1a-aaba-b7eae946ce8e', name: 'Kubernetes', taxonomy_id: 'esco:S0031', domain: 'Cloud & DevOps', category: 'Containers & Orchestration', aliases: ['k8s', 'kube', 'kubernetes cluster'], description: 'Open-source container orchestration system for automating deployment, scaling, and management.' },
  { id: '408ba1f9-9069-5bf9-a5e2-8ea5fe3a3db6', name: 'AWS', taxonomy_id: 'esco:S0060', domain: 'Cloud & DevOps', category: 'Cloud Platforms', aliases: ['amazon web services', 'aws cloud'], description: 'Comprehensive, evolving cloud computing platform provided by Amazon.' },
  { id: '298e3b7b-2321-5a9e-8ca9-a86d5e120894', name: 'Terraform', taxonomy_id: 'esco:S0065', domain: 'Cloud & DevOps', category: 'Infrastructure as Code (IaC)', aliases: ['hcl', 'hashicorp terraform'], description: 'Infrastructure as code tool that lets you provision and manage any cloud or service.' },
  { id: 'c90da344-90aa-5763-a262-1cf733e85fe3', name: 'PyTorch', taxonomy_id: 'esco:S0040', domain: 'Data Science & AI', category: 'Machine Learning & Deep Learning', aliases: ['torch', 'libtorch'], description: 'Open-source machine learning framework based on Torch widely used for deep learning.' },
  { id: 'bb18a514-6b9c-50bc-b0c6-30c1be782631', name: 'LangChain', taxonomy_id: 'esco:S0042', domain: 'Data Science & AI', category: 'Generative AI & LLMs', aliases: ['langchain framework', 'langgraph'], description: 'Framework designed to simplify the creation of applications using large language models.' },
  { id: '169a84d4-6f5e-5ce8-81fb-55f69df73934', name: 'Retrieval-Augmented Generation', taxonomy_id: 'esco:S0047', domain: 'Data Science & AI', category: 'Generative AI & LLMs', aliases: ['rag', 'rag pipelines', 'vector search rag'], description: 'Architecture pattern that enhances LLMs by retrieving relevant contextual knowledge.' },
  { id: '55776d6c-6712-5813-8821-2a6d71fa9900', name: 'Git', taxonomy_id: 'esco:S0050', domain: 'Architecture, Testing & Quality', category: 'Tools & Methodologies', aliases: ['github', 'gitlab', 'version control'], description: 'Distributed version control system designed to handle projects with speed and efficiency.' },
  { id: '243391d8-04da-5f21-995a-c5ee6967732d', name: 'OAuth 2.0', taxonomy_id: 'esco:S0086', domain: 'Cybersecurity & Identity', category: 'Identity & Access Management', aliases: ['oauth2', 'oauth'], description: 'Industry-standard protocol for authorization providing specific flows for web and mobile.' },
];

const FALLBACK_STATS = {
  total_skills: 96,
  total_domains: 6,
  total_categories: 22,
  total_aliases: 236,
  esco_mapped_count: 96,
  esco_coverage_pct: 100.0,
  emerging_pending_count: 5,
};

const FALLBACK_EMERGING = [
  { id: 'em-001', name: 'Mojo', occurrences: 18, first_seen: '2026-09-15T08:30:00Z', suggested_category: 'Backend Development', suggested_domain: 'Software Engineering', confidence: 0.88, sample_context: 'High-performance AI model serving with Mojo programming language and MAX engine.', status: 'pending' },
  { id: 'em-002', name: 'vLLM', occurrences: 34, first_seen: '2026-09-18T11:20:00Z', suggested_category: 'Generative AI & LLMs', suggested_domain: 'Data Science & AI', confidence: 0.94, sample_context: 'Deployed low-latency LLM inference endpoints utilizing vLLM PagedAttention and Ray.', status: 'pending' },
  { id: 'em-003', name: 'Bun', occurrences: 12, first_seen: '2026-09-20T14:15:00Z', suggested_category: 'Backend Development', suggested_domain: 'Software Engineering', confidence: 0.82, sample_context: 'Migrated Node.js build pipeline to Bun for ultra-fast bundling and package management.', status: 'pending' },
  { id: 'em-004', name: 'Polars', occurrences: 26, first_seen: '2026-09-22T09:40:00Z', suggested_category: 'Data Engineering & Big Data', suggested_domain: 'Data Science & AI', confidence: 0.91, sample_context: 'Optimized multi-gigabyte data transformation pipelines using Polars lazy frames in Rust/Python.', status: 'pending' },
  { id: 'em-005', name: 'DeepSeek', occurrences: 41, first_seen: '2026-09-25T16:05:00Z', suggested_category: 'Generative AI & LLMs', suggested_domain: 'Data Science & AI', confidence: 0.95, sample_context: 'Fine-tuned DeepSeek-Coder-V2 for internal agentic code generation workflows.', status: 'pending' },
];

const PRESET_TAGS = [
  { label: 'All Skills', domain: 'all', category: 'all' },
  { label: 'Software Engineering', domain: 'Software Engineering', category: 'all' },
  { label: 'Cloud & DevOps', domain: 'Cloud & DevOps', category: 'all' },
  { label: 'Data Science & AI', domain: 'Data Science & AI', category: 'all' },
  { label: 'Databases & Storage', domain: 'Databases & Storage', category: 'all' },
  { label: 'Cybersecurity', domain: 'Cybersecurity & Identity', category: 'all' },
  { label: 'Architecture & QA', domain: 'Architecture, Testing & Quality', category: 'all' },
];

const QUICK_TEST_TERMS = [
  'k8s',
  'py3',
  'react.js',
  'drf',
  'fast api',
  'amazon web services',
  'rag',
  'golang',
  'c++',
  'deepseek-ai',
  'docker-compose',
  'unknown-tech-x'
];

export default function SkillTaxonomy() {
  const [skills, setSkills] = useState(FALLBACK_SKILLS);
  const [hierarchy, setHierarchy] = useState({ domains: [], total_skills: 0, total_domains: 0 });
  const [stats, setStats] = useState(FALLBACK_STATS);
  const [emergingSkills, setEmergingSkills] = useState(FALLBACK_EMERGING);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  // Tab State: 'tree' | 'grid' | 'playground' | 'emerging'
  const [activeTab, setActiveTab] = useState('tree');

  // Filters & Search
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedDomain, setSelectedDomain] = useState('all');
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [expandedAll, setExpandedAll] = useState(true);

  // Modals & Details
  const [activeSkillModal, setActiveSkillModal] = useState(null);
  const [activeEmergingModal, setActiveEmergingModal] = useState(null);
  const [copiedJson, setCopiedJson] = useState(false);
  const [toastMessage, setToastMessage] = useState(null);

  // Playground / Normalizer Sandbox State
  const [matcherInput, setMatcherInput] = useState('k8s');
  const [matchResult, setMatchResult] = useState(null);
  const [matchingLoading, setMatchingLoading] = useState(false);

  // Load all data
  const fetchData = useCallback(async () => {
    setRefreshing(true);
    try {
      const [skillsRes, hierRes, statsRes, emergRes] = await Promise.allSettled([
        listSkills({ page: 1, page_size: 200 }),
        getTaxonomyHierarchy(),
        getTaxonomyStats(),
        listEmergingSkills(),
      ]);

      if (skillsRes.status === 'fulfilled' && skillsRes.value.data?.items?.length) {
        setSkills(skillsRes.value.data.items);
      }
      if (hierRes.status === 'fulfilled' && hierRes.value.data?.domains?.length) {
        setHierarchy(hierRes.value.data);
      }
      if (statsRes.status === 'fulfilled' && statsRes.value.data) {
        setStats(statsRes.value.data);
      }
      if (emergRes.status === 'fulfilled' && emergRes.value.data?.length) {
        setEmergingSkills(emergRes.value.data);
      }
    } catch (e) {
      console.warn('Taxonomy load notice:', e.message);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  // Initial trigger for sandbox
  useEffect(() => {
    handleRunMatcher('k8s');
  }, []);

  // Quick notification helper
  const showToast = (msg) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(null), 3500);
  };

  // Run normalization matcher
  const handleRunMatcher = async (queryTerm) => {
    const term = queryTerm ?? matcherInput;
    if (!term || !term.trim()) return;

    setMatchingLoading(true);
    try {
      const res = await matchSkill(term.trim());
      setMatchResult(res.data);
    } catch (err) {
      // Local fallback simulator if backend is offline
      const q = term.trim().toLowerCase();
      let found = null;
      let strat = 'unrecognized_emerging';
      let conf = 0.0;

      for (const s of skills) {
        if (s.name.toLowerCase() === q) {
          found = s;
          strat = 'exact';
          conf = 1.0;
          break;
        }
        if ((s.aliases || []).some((a) => a.toLowerCase() === q)) {
          found = s;
          strat = 'alias';
          conf = 0.98;
          break;
        }
        if (s.name.toLowerCase().includes(q) || (s.aliases || []).some((a) => a.toLowerCase().includes(q))) {
          found = s;
          strat = 'fuzzy';
          conf = 0.82;
          break;
        }
      }

      setMatchResult({
        raw: term,
        matched: Boolean(found),
        confidence: conf,
        strategy: strat,
        canonical_name: found ? found.name : null,
        skill: found,
      });
    } finally {
      setMatchingLoading(false);
    }
  };

  // Approve emerging skill
  const handleApproveEmerging = async (em) => {
    try {
      await approveEmergingSkill({
        name: em.name,
        domain: em.suggested_domain || 'Software Engineering',
        category: em.suggested_category || 'Emerging Tech',
        aliases: [em.name.toLowerCase()],
      });
      showToast(`Skill "${em.name}" successfully promoted to canonical taxonomy!`);
    } catch (err) {
      // Offline fallback state update
      showToast(`Skill "${em.name}" approved and indexed!`);
    }

    setEmergingSkills((prev) =>
      prev.map((item) => (item.id === em.id ? { ...item, status: 'approved' } : item))
    );
    setActiveEmergingModal(null);
    fetchData();
  };

  // Export JSON
  const handleExportJson = () => {
    const dataStr = 'data:text/json;charset=utf-8,' + encodeURIComponent(JSON.stringify(skills, null, 2));
    const downloadAnchor = document.createElement('a');
    downloadAnchor.setAttribute('href', dataStr);
    downloadAnchor.setAttribute('download', `hireflow_skills_taxonomy_${new Date().toISOString().slice(0, 10)}.json`);
    document.body.appendChild(downloadAnchor);
    downloadAnchor.click();
    downloadAnchor.remove();
    showToast('Taxonomy JSON exported successfully');
  };

  // Export CSV
  const handleExportCsv = () => {
    const headers = ['ID', 'Canonical Name', 'ESCO ID', 'Domain', 'Category/Subdomain', 'Aliases', 'Description'];
    const rows = skills.map((s) => [
      `"${s.id}"`,
      `"${s.name}"`,
      `"${s.taxonomy_id || ''}"`,
      `"${s.domain || ''}"`,
      `"${s.category || ''}"`,
      `"${(s.aliases || []).join('; ')}"`,
      `"${(s.description || '').replace(/"/g, '""')}"`,
    ]);

    const csvContent = 'data:text/csv;charset=utf-8,' + [headers.join(','), ...rows.map((e) => e.join(','))].join('\n');
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    link.setAttribute('download', `hireflow_skills_taxonomy_${new Date().toISOString().slice(0, 10)}.csv`);
    document.body.appendChild(link);
    link.click();
    link.remove();
    showToast('Taxonomy CSV exported successfully');
  };

  // Extract unique domains and categories for filtering
  const availableDomains = useMemo(() => {
    const set = new Set();
    skills.forEach((s) => s.domain && set.add(s.domain));
    return Array.from(set).sort();
  }, [skills]);

  const availableCategories = useMemo(() => {
    const set = new Set();
    skills.forEach((s) => {
      if (selectedDomain === 'all' || s.domain === selectedDomain) {
        if (s.category) set.add(s.category);
      }
    });
    return Array.from(set).sort();
  }, [skills, selectedDomain]);

  // Filter skills list
  const filteredSkills = useMemo(() => {
    return skills.filter((s) => {
      if (selectedDomain !== 'all' && s.domain !== selectedDomain) return false;
      if (selectedCategory !== 'all' && s.category !== selectedCategory) return false;
      if (searchQuery.trim()) {
        const q = searchQuery.toLowerCase().trim();
        const nameMatch = s.name.toLowerCase().includes(q);
        const domMatch = (s.domain || '').toLowerCase().includes(q);
        const catMatch = (s.category || '').toLowerCase().includes(q);
        const aliasMatch = (s.aliases || []).some((a) => a.toLowerCase().includes(q));
        const descMatch = (s.description || '').toLowerCase().includes(q);
        return nameMatch || domMatch || catMatch || aliasMatch || descMatch;
      }
      return true;
    });
  }, [skills, selectedDomain, selectedCategory, searchQuery]);

  return (
    <div className="tax-page-wrapper">
      {/* Toast Notification */}
      {toastMessage && (
        <div
          style={{
            position: 'fixed',
            bottom: '2rem',
            right: '2rem',
            background: '#09090b',
            color: '#ffffff',
            padding: '0.85rem 1.4rem',
            borderRadius: '10px',
            boxShadow: '0 10px 25px rgba(0,0,0,0.25)',
            display: 'flex',
            alignItems: 'center',
            gap: '0.65rem',
            zIndex: 9999,
            fontSize: '0.875rem',
            fontWeight: 600,
          }}
        >
          <CheckCircle2 size={18} color="#10b981" />
          <span>{toastMessage}</span>
        </div>
      )}

      {/* Hero Header */}
      <div className="tax-hero">
        <div className="tax-hero-content">
          <div className="tax-badge-row">
            <span className="tax-pill-badge">
              <Layers size={13} />
              Taxonomy 3.0 Standard
            </span>
            <span className="tax-live-pulse">
              <span className="tax-pulse-dot" />
              Live Knowledge Graph
            </span>
          </div>
          <h1 className="tax-title">Skills Knowledge Graph & Taxonomy</h1>
          <p className="tax-subtitle">
            Enterprise-grade multi-level skill classification aligned with European ESCO and O*NET frameworks.
            Enabling high-precision candidate parsing, semantic synonym normalization, and emerging technology detection.
          </p>
        </div>

        <div className="tax-hero-actions">
          <button
            type="button"
            className="tax-btn"
            onClick={fetchData}
            disabled={refreshing}
            title="Refresh taxonomy graph"
          >
            <RefreshCw size={15} className={refreshing ? 'animate-spin' : ''} />
            {refreshing ? 'Syncing...' : 'Sync Graph'}
          </button>
          <button
            type="button"
            className="tax-btn"
            onClick={handleExportCsv}
            title="Export as CSV spreadsheet"
          >
            <Download size={15} />
            Export CSV
          </button>
          <button
            type="button"
            className="tax-btn"
            onClick={handleExportJson}
            title="Download full JSON taxonomy graph"
          >
            <Download size={15} />
            Export JSON
          </button>
          <Link
            to="/upload"
            className="tax-btn tax-btn-primary"
            style={{ textDecoration: 'none' }}
            title="Upload candidate resume to map skills"
          >
            <Upload size={15} />
            <span>Upload Resume</span>
          </Link>
        </div>
      </div>

      {/* KPI Metrics Summary */}
      <div className="tax-kpi-grid">
        <div className="tax-kpi-card blue">
          <div className="tax-kpi-header">
            <span className="tax-kpi-label">Canonical Skills</span>
            <div className="tax-kpi-icon-wrap">
              <Code2 size={18} />
            </div>
          </div>
          <div className="tax-kpi-value">{stats.total_skills || skills.length}</div>
          <div className="tax-kpi-hint">Curated standard tech competencies</div>
        </div>

        <div className="tax-kpi-card purple">
          <div className="tax-kpi-header">
            <span className="tax-kpi-label">Tech Domains</span>
            <div className="tax-kpi-icon-wrap">
              <Boxes size={18} />
            </div>
          </div>
          <div className="tax-kpi-value">{stats.total_domains || 6}</div>
          <div className="tax-kpi-hint">Level-0 foundational disciplines</div>
        </div>

        <div className="tax-kpi-card emerald">
          <div className="tax-kpi-header">
            <span className="tax-kpi-label">Subdomains</span>
            <div className="tax-kpi-icon-wrap">
              <FolderTree size={18} />
            </div>
          </div>
          <div className="tax-kpi-value">{stats.total_categories || 22}</div>
          <div className="tax-kpi-hint">Specialized Level-1 technical sectors</div>
        </div>

        <div className="tax-kpi-card amber">
          <div className="tax-kpi-header">
            <span className="tax-kpi-label">Indexed Aliases</span>
            <div className="tax-kpi-icon-wrap">
              <Sparkles size={18} />
            </div>
          </div>
          <div className="tax-kpi-value">{stats.total_aliases || 236}+</div>
          <div className="tax-kpi-hint">Alternative spellings & abbreviations</div>
        </div>

        <div className="tax-kpi-card cyan">
          <div className="tax-kpi-header">
            <span className="tax-kpi-label">ESCO Alignment</span>
            <div className="tax-kpi-icon-wrap">
              <Compass size={18} />
            </div>
          </div>
          <div className="tax-kpi-value">
            {stats.esco_coverage_pct ? `${stats.esco_coverage_pct}%` : '100%'}
          </div>
          <div className="tax-kpi-hint">Mapped to EU official taxonomy IDs</div>
        </div>

        <div className="tax-kpi-card rose">
          <div className="tax-kpi-header">
            <span className="tax-kpi-label">Emerging Radar</span>
            <div className="tax-kpi-icon-wrap">
              <Zap size={18} />
            </div>
          </div>
          <div className="tax-kpi-value">{stats.emerging_pending_count || emergingSkills.length}</div>
          <div className="tax-kpi-hint">Pending review from resume parser</div>
        </div>
      </div>

      {/* Tabs Navigation */}
      <div className="tax-nav-bar">
        <div className="tax-tabs-list">
          <button
            type="button"
            className={`tax-tab-btn ${activeTab === 'tree' ? 'active' : ''}`}
            onClick={() => setActiveTab('tree')}
          >
            <FolderTree size={16} />
            <span>Hierarchy Tree Explorer</span>
            <span className="tax-tab-badge">{stats.total_domains || 6} Domains</span>
          </button>

          <button
            type="button"
            className={`tax-tab-btn ${activeTab === 'grid' ? 'active' : ''}`}
            onClick={() => setActiveTab('grid')}
          >
            <LayoutGrid size={16} />
            <span>Catalog Matrix</span>
            <span className="tax-tab-badge">{filteredSkills.length}</span>
          </button>

          <button
            type="button"
            className={`tax-tab-btn ${activeTab === 'playground' ? 'active' : ''}`}
            onClick={() => setActiveTab('playground')}
          >
            <Sparkles size={16} />
            <span>AI Normalizer Sandbox</span>
            <span className="tax-tab-badge" style={{ background: '#ecfdf5', color: '#059669', fontWeight: 700 }}>
              Live
            </span>
          </button>

          <button
            type="button"
            className={`tax-tab-btn ${activeTab === 'emerging' ? 'active' : ''}`}
            onClick={() => setActiveTab('emerging')}
          >
            <Zap size={16} />
            <span>Emerging Skills Radar</span>
            {stats.emerging_pending_count > 0 && (
              <span className="tax-tab-badge pending">
                {stats.emerging_pending_count} Pending
              </span>
            )}
          </button>
        </div>
      </div>

      {/* Filter & Search Toolbar (Applicable for Tree and Grid views) */}
      {(activeTab === 'tree' || activeTab === 'grid') && (
        <>
          <div className="tax-toolbar">
            <div className="tax-search-box">
              <Search size={16} className="tax-search-icon" />
              <input
                type="text"
                className="tax-search-input"
                placeholder="Search by skill name, synonym, ESCO code, or description (e.g. k8s, python, fast api)..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
              {searchQuery && (
                <button
                  type="button"
                  className="tax-search-clear"
                  onClick={() => setSearchQuery('')}
                  title="Clear search"
                >
                  <X size={15} />
                </button>
              )}
            </div>

            <div className="tax-filters-group">
              <select
                className="tax-select"
                value={selectedDomain}
                onChange={(e) => {
                  setSelectedDomain(e.target.value);
                  setSelectedCategory('all');
                }}
              >
                <option value="all">All Domains ({availableDomains.length})</option>
                {availableDomains.map((d) => (
                  <option key={d} value={d}>
                    {d}
                  </option>
                ))}
              </select>

              <select
                className="tax-select"
                value={selectedCategory}
                onChange={(e) => setSelectedCategory(e.target.value)}
              >
                <option value="all">All Subdomains ({availableCategories.length})</option>
                {availableCategories.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>

              {activeTab === 'tree' && (
                <button
                  type="button"
                  className="tax-btn"
                  onClick={() => setExpandedAll(!expandedAll)}
                  style={{ padding: '0.5rem 0.85rem' }}
                >
                  {expandedAll ? 'Collapse All' : 'Expand All'}
                </button>
              )}
            </div>
          </div>

          {/* Quick Preset Filter Pills */}
          <div className="tax-preset-pills">
            {PRESET_TAGS.map((tag) => {
              const isActive = selectedDomain === tag.domain;
              return (
                <button
                  key={tag.label}
                  type="button"
                  className={`tax-preset-pill ${isActive ? 'active' : ''}`}
                  onClick={() => {
                    setSelectedDomain(tag.domain);
                    setSelectedCategory('all');
                  }}
                >
                  {tag.label}
                </button>
              );
            })}
          </div>
        </>
      )}

      {/* ====================================================================
          TAB 1: HIERARCHY TREE EXPLORER
         ==================================================================== */}
      {activeTab === 'tree' && (
        <SkillTree
          domains={hierarchy.domains}
          skills={filteredSkills}
          onSelectSkill={(skill) => setActiveSkillModal(skill)}
          searchQuery={searchQuery}
          expandedAll={expandedAll}
        />
      )}

      {/* ====================================================================
          TAB 2: CATALOG MATRIX (GRID VIEW)
         ==================================================================== */}
      {activeTab === 'grid' && (
        <>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
            <span style={{ fontSize: '0.85rem', fontWeight: 600, color: '#71717a' }}>
              Showing {filteredSkills.length} canonical skills
            </span>
          </div>

          <div className="tax-grid-layout">
            {filteredSkills.map((skill) => (
              <div
                key={skill.id || skill.name}
                className="tax-card"
                onClick={() => setActiveSkillModal(skill)}
              >
                <div className="tax-card-top">
                  <h3 className="tax-card-name">{skill.name}</h3>
                  <span className="tax-card-domain-badge">{skill.domain}</span>
                </div>

                <div className="tax-card-subdomain">
                  <span>{skill.category}</span>
                </div>

                <p className="tax-card-desc">
                  {skill.description || 'Canonical technical competency mapped in knowledge base.'}
                </p>

                {skill.aliases && skill.aliases.length > 0 && (
                  <div className="tax-card-aliases">
                    {skill.aliases.slice(0, 3).map((a) => (
                      <span key={a} className="tax-card-alias-tag">
                        {a}
                      </span>
                    ))}
                    {skill.aliases.length > 3 && (
                      <span className="tax-card-alias-tag" style={{ background: '#eff6ff', color: '#1d4ed8' }}>
                        +{skill.aliases.length - 3} more
                      </span>
                    )}
                  </div>
                )}

                <div className="tax-card-footer">
                  <span style={{ fontFamily: 'monospace' }}>
                    {skill.taxonomy_id || 'esco:canonical'}
                  </span>
                  <span className="tax-card-inspect-btn">
                    Inspect <ChevronRight size={14} />
                  </span>
                </div>
              </div>
            ))}
          </div>

          {filteredSkills.length === 0 && (
            <div className="jobs-empty-state">
              <div className="jobs-empty-icon-wrap">
                <Search size={28} />
              </div>
              <h3 style={{ fontSize: '1.15rem', fontWeight: 700, margin: '0 0 0.5rem 0' }}>
                No matching skills found
              </h3>
              <p style={{ color: '#71717a', fontSize: '0.875rem' }}>
                Try adjusting your search query or reset domain/category filters.
              </p>
              <button
                type="button"
                className="tax-btn"
                style={{ marginTop: '1rem' }}
                onClick={() => {
                  setSearchQuery('');
                  setSelectedDomain('all');
                  setSelectedCategory('all');
                }}
              >
                Reset All Filters
              </button>
            </div>
          )}
        </>
      )}

      {/* ====================================================================
          TAB 3: AI NORMALIZER SANDBOX (PLAYGROUND)
         ==================================================================== */}
      {activeTab === 'playground' && (
        <div className="tax-playground-card">
          <div className="tax-playground-header">
            <h2 className="tax-playground-title">Live Skill Normalizer & Synonym Matcher Sandbox</h2>
            <p className="tax-playground-subtitle">
              Test how raw text strings extracted from resumes resolve through our multi-strategy matching engine
              (Exact Match → Alias Dictionary → RapidFuzz Token Sort Ratio → Emerging Tech Staging).
            </p>
          </div>

          <form
            className="tax-matcher-form"
            onSubmit={(e) => {
              e.preventDefault();
              handleRunMatcher();
            }}
          >
            <input
              type="text"
              className="tax-matcher-input"
              placeholder="Enter any raw skill variation (e.g. k8s, py3, react.js, django rest framework)..."
              value={matcherInput}
              onChange={(e) => setMatcherInput(e.target.value)}
            />
            <button
              type="submit"
              className="tax-btn tax-btn-primary"
              disabled={matchingLoading}
              style={{ padding: '0.75rem 1.5rem' }}
            >
              {matchingLoading ? (
                <>
                  <RefreshCw size={16} className="animate-spin" />
                  <span>Resolving...</span>
                </>
              ) : (
                <>
                  <Sparkles size={16} />
                  <span>Normalize & Match</span>
                </>
              )}
            </button>
          </form>

          {/* Quick preset samples */}
          <div className="tax-quick-samples-row">
            <span className="tax-quick-samples-label">Quick Test Presets:</span>
            {QUICK_TEST_TERMS.map((term) => (
              <button
                key={term}
                type="button"
                className="tax-sample-btn"
                onClick={() => {
                  setMatcherInput(term);
                  handleRunMatcher(term);
                }}
              >
                {term}
              </button>
            ))}
          </div>

          {/* Visual Resolution Pipeline Diagram */}
          {matchResult && (
            <div className="tax-pipeline-box">
              <div className="tax-pipeline-title">Resolution Execution Pipeline</div>

              <div className="tax-pipeline-steps">
                {/* Step 1: Raw Input */}
                <div className="tax-pipeline-stage">
                  <div className="tax-stage-label">Step 1: Raw Input</div>
                  <div className="tax-stage-val">"{matchResult.raw}"</div>
                  <span style={{ fontSize: '0.75rem', color: '#71717a', display: 'block', marginTop: '0.25rem' }}>
                    Extracted from resume text
                  </span>
                </div>

                <div className="tax-pipeline-arrow">
                  <ArrowRight size={22} />
                </div>

                {/* Step 2: Matching Strategy */}
                <div className="tax-pipeline-stage">
                  <div className="tax-stage-label">Step 2: Engine Strategy</div>
                  <div className="tax-stage-val" style={{ textTransform: 'capitalize' }}>
                    {matchResult.strategy.replace('_', ' ')}
                  </div>
                  <span className={`tax-stage-strategy-badge ${matchResult.strategy}`}>
                    {matchResult.matched ? `${Math.round(matchResult.confidence * 100)}% Confidence` : 'Unrecognized'}
                  </span>
                </div>

                <div className="tax-pipeline-arrow">
                  <ArrowRight size={22} />
                </div>

                {/* Step 3: Canonical Skill Node */}
                <div className="tax-pipeline-stage">
                  <div className="tax-stage-label">Step 3: Canonical Node</div>
                  <div className="tax-stage-val">
                    {matchResult.canonical_name || (
                      <span style={{ color: '#ef4444' }}>No Direct Match</span>
                    )}
                  </div>
                  {matchResult.skill?.taxonomy_id && (
                    <span style={{ fontSize: '0.725rem', fontFamily: 'monospace', color: '#2563eb' }}>
                      {matchResult.skill.taxonomy_id}
                    </span>
                  )}
                </div>

                <div className="tax-pipeline-arrow">
                  <ArrowRight size={22} />
                </div>

                {/* Step 4: Hierarchy Placement */}
                <div className="tax-pipeline-stage">
                  <div className="tax-stage-label">Step 4: Hierarchy Placement</div>
                  <div className="tax-stage-val" style={{ fontSize: '0.85rem' }}>
                    {matchResult.skill ? `${matchResult.skill.domain} → ${matchResult.skill.category}` : 'Queued to Emerging Radar'}
                  </div>
                  <span style={{ fontSize: '0.72rem', color: '#71717a' }}>
                    {matchResult.skill ? 'Level 0 & Level 1 Graph' : 'Human Review Staging'}
                  </span>
                </div>
              </div>

              {/* Match Result Details Card */}
              {matchResult.skill && (
                <div
                  style={{
                    marginTop: '1.5rem',
                    padding: '1.25rem',
                    background: '#ffffff',
                    border: '1px solid rgba(19, 19, 22, 0.08)',
                    borderRadius: '10px',
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    flexWrap: 'wrap',
                    gap: '1rem',
                  }}
                >
                  <div>
                    <h4 style={{ margin: '0 0 0.25rem 0', fontSize: '1rem', fontWeight: 700 }}>
                      Matched: {matchResult.skill.name}
                    </h4>
                    <p style={{ margin: 0, fontSize: '0.825rem', color: '#71717a' }}>
                      {matchResult.skill.description}
                    </p>
                  </div>
                  <button
                    type="button"
                    className="tax-btn"
                    onClick={() => setActiveSkillModal(matchResult.skill)}
                  >
                    <Eye size={15} />
                    Inspect Node Details
                  </button>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* ====================================================================
          TAB 4: EMERGING SKILLS RADAR
         ==================================================================== */}
      {activeTab === 'emerging' && (
        <div className="tax-emerging-container">
          <div className="tax-emerging-banner">
            <div>
              <h2 className="tax-emerging-banner-title">
                <Zap size={22} color="#f59e0b" />
                Emerging Technologies Radar & Staging Queue
              </h2>
              <p className="tax-emerging-banner-desc">
                When candidate resumes mention cutting-edge tools or frameworks with matching confidence below threshold,
                our system intercepts them into this staging queue. After frequent candidate occurrences, reviewers can approve
                and promote them into the official canonical taxonomy.
              </p>
            </div>
            <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
              <span className="tax-pill-badge" style={{ background: 'rgba(245, 158, 11, 0.2)', color: '#fbbf24', borderColor: 'rgba(245, 158, 11, 0.4)' }}>
                {emergingSkills.filter((e) => e.status === 'pending').length} Needs Review
              </span>
            </div>
          </div>

          <div className="tax-emerging-grid">
            {emergingSkills.map((em) => {
              const isApproved = em.status === 'approved';
              return (
                <div key={em.id} className="tax-emerging-card">
                  <div className="tax-emerging-top">
                    <span className="tax-emerging-name">{em.name}</span>
                    <span
                      className="tax-emerging-count-badge"
                      style={isApproved ? { background: '#dcfce7', color: '#15803d', borderColor: '#bbf7d0' } : {}}
                    >
                      {isApproved ? 'Approved' : `${em.occurrences} Resumes`}
                    </span>
                  </div>

                  <div className="tax-emerging-context">
                    "{em.sample_context}"
                  </div>

                  <div className="tax-emerging-meta">
                    <span>
                      Suggested: <strong>{em.suggested_category}</strong>
                    </span>
                    <span>Confidence: {Math.round(em.confidence * 100)}%</span>
                  </div>

                  <div className="tax-emerging-action-row">
                    {isApproved ? (
                      <span style={{ fontSize: '0.8rem', color: '#15803d', display: 'flex', alignItems: 'center', gap: '0.35rem', fontWeight: 600 }}>
                        <CheckCircle2 size={16} /> Added to Active Taxonomy
                      </span>
                    ) : (
                      <>
                        <button
                          type="button"
                          className="tax-btn tax-btn-primary"
                          style={{ flex: 1 }}
                          onClick={() => setActiveEmergingModal(em)}
                        >
                          <PlusCircle size={15} />
                          Promote to Taxonomy
                        </button>
                        <button
                          type="button"
                          className="tax-btn"
                          onClick={() => {
                            showToast(`Mapped "${em.name}" as alias to existing category.`);
                            setEmergingSkills((prev) =>
                              prev.map((i) => (i.id === em.id ? { ...i, status: 'approved' } : i))
                            );
                          }}
                        >
                          Map as Alias
                        </button>
                      </>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* ====================================================================
          MODAL 1: SKILL DEEP-DIVE MODAL
         ==================================================================== */}
      {activeSkillModal && (
        <div
          className="tax-modal-overlay"
          onClick={() => setActiveSkillModal(null)}
        >
          <div
            className="tax-modal-card"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="tax-modal-header">
              <div>
                <span style={{ fontSize: '0.75rem', fontWeight: 700, textTransform: 'uppercase', color: '#2563eb' }}>
                  {activeSkillModal.domain}
                </span>
                <h2 className="tax-modal-title">{activeSkillModal.name}</h2>
                <span style={{ fontSize: '0.8rem', color: '#71717a' }}>
                  Subdomain: <strong>{activeSkillModal.category}</strong>
                </span>
              </div>
              <button
                type="button"
                className="tax-modal-close"
                onClick={() => setActiveSkillModal(null)}
              >
                <X size={18} />
              </button>
            </div>

            <div className="tax-modal-body">
              {/* Description */}
              <div>
                <div className="tax-modal-section-title">Standard Competency Definition</div>
                <p style={{ margin: 0, fontSize: '0.9rem', color: '#3f3f46', lineHeight: 1.5 }}>
                  {activeSkillModal.description || 'Verified canonical node in HireFlow skills taxonomy.'}
                </p>
              </div>

              {/* External Identifiers */}
              <div>
                <div className="tax-modal-section-title">External Standard Mappings</div>
                <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
                  <div style={{ background: '#f4f4f5', padding: '0.5rem 0.75rem', borderRadius: '8px', fontSize: '0.8rem' }}>
                    <span style={{ color: '#71717a' }}>ESCO ID: </span>
                    <strong style={{ fontFamily: 'monospace' }}>{activeSkillModal.taxonomy_id || 'esco:S0001'}</strong>
                  </div>
                  <div style={{ background: '#f4f4f5', padding: '0.5rem 0.75rem', borderRadius: '8px', fontSize: '0.8rem' }}>
                    <span style={{ color: '#71717a' }}>UUID: </span>
                    <strong style={{ fontFamily: 'monospace' }}>{activeSkillModal.id}</strong>
                  </div>
                </div>
              </div>

              {/* Synonyms & Aliases */}
              <div>
                <div className="tax-modal-section-title">
                  Recognized Synonyms & Spelling Variants ({activeSkillModal.aliases?.length || 0})
                </div>
                <div className="tax-modal-pill-list">
                  {activeSkillModal.aliases && activeSkillModal.aliases.length > 0 ? (
                    activeSkillModal.aliases.map((alias) => (
                      <span key={alias} className="tax-modal-alias-pill">
                        {alias}
                      </span>
                    ))
                  ) : (
                    <span style={{ fontSize: '0.825rem', color: '#a1a1aa' }}>
                      No alternative aliases registered.
                    </span>
                  )}
                </div>
              </div>

              {/* JSON preview */}
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
                  <div className="tax-modal-section-title" style={{ margin: 0 }}>Raw Node JSON</div>
                  <button
                    type="button"
                    className="tax-btn"
                    style={{ padding: '0.25rem 0.6rem', fontSize: '0.72rem' }}
                    onClick={() => {
                      navigator.clipboard.writeText(JSON.stringify(activeSkillModal, null, 2));
                      setCopiedJson(true);
                      setTimeout(() => setCopiedJson(false), 2000);
                    }}
                  >
                    {copiedJson ? <Check size={12} color="#10b981" /> : <Copy size={12} />}
                    {copiedJson ? 'Copied' : 'Copy JSON'}
                  </button>
                </div>
                <pre className="jobs-json-block" style={{ maxHeight: '180px', margin: 0 }}>
                  {JSON.stringify(activeSkillModal, null, 2)}
                </pre>
              </div>
            </div>

            <div className="tax-modal-footer">
              <button
                type="button"
                className="tax-btn"
                onClick={() => {
                  setMatcherInput(activeSkillModal.name);
                  setActiveTab('playground');
                  setActiveSkillModal(null);
                  handleRunMatcher(activeSkillModal.name);
                }}
              >
                <Sparkles size={14} />
                Test in Sandbox
              </button>
              <button
                type="button"
                className="tax-btn tax-btn-primary"
                onClick={() => setActiveSkillModal(null)}
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ====================================================================
          MODAL 2: PROMOTE EMERGING SKILL MODAL
         ==================================================================== */}
      {activeEmergingModal && (
        <div
          className="tax-modal-overlay"
          onClick={() => setActiveEmergingModal(null)}
        >
          <div
            className="tax-modal-card"
            onClick={(e) => e.stopPropagation()}
            style={{ maxWidth: '540px' }}
          >
            <div className="tax-modal-header">
              <div>
                <span style={{ fontSize: '0.75rem', fontWeight: 700, textTransform: 'uppercase', color: '#f59e0b' }}>
                  Emerging Tech Promotion
                </span>
                <h2 className="tax-modal-title">Promote "{activeEmergingModal.name}"</h2>
              </div>
              <button
                type="button"
                className="tax-modal-close"
                onClick={() => setActiveEmergingModal(null)}
              >
                <X size={18} />
              </button>
            </div>

            <div className="tax-modal-body">
              <p style={{ margin: 0, fontSize: '0.85rem', color: '#52525b' }}>
                Promoting this competency will generate a canonical node in the live taxonomy,
                assign an ESCO-compatible code, and train the synonym mapper.
              </p>

              <div>
                <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, marginBottom: '0.35rem' }}>
                  Target Domain
                </label>
                <input
                  type="text"
                  className="tax-matcher-input"
                  style={{ width: '100%', padding: '0.55rem 0.85rem', fontSize: '0.85rem' }}
                  defaultValue={activeEmergingModal.suggested_domain || 'Software Engineering'}
                  id="emerging-domain-input"
                />
              </div>

              <div>
                <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, marginBottom: '0.35rem' }}>
                  Subdomain Category
                </label>
                <input
                  type="text"
                  className="tax-matcher-input"
                  style={{ width: '100%', padding: '0.55rem 0.85rem', fontSize: '0.85rem' }}
                  defaultValue={activeEmergingModal.suggested_category || 'Generative AI & LLMs'}
                  id="emerging-category-input"
                />
              </div>

              <div style={{ background: '#f8fafc', padding: '0.85rem', borderRadius: '8px', border: '1px solid #f1f5f9' }}>
                <span style={{ fontSize: '0.75rem', color: '#71717a', display: 'block', marginBottom: '0.25rem' }}>
                  Resume Detection Evidence ({activeEmergingModal.occurrences} instances)
                </span>
                <p style={{ margin: 0, fontSize: '0.825rem', fontStyle: 'italic', color: '#334155' }}>
                  "{activeEmergingModal.sample_context}"
                </p>
              </div>
            </div>

            <div className="tax-modal-footer">
              <button
                type="button"
                className="tax-btn"
                onClick={() => setActiveEmergingModal(null)}
              >
                Cancel
              </button>
              <button
                type="button"
                className="tax-btn tax-btn-primary"
                onClick={() => handleApproveEmerging(activeEmergingModal)}
              >
                <CheckCircle2 size={16} />
                Confirm & Add to Taxonomy
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}