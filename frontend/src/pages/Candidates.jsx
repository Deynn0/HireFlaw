import React, { useEffect, useState, useMemo } from 'react';
import { Link } from 'react-router-dom';
import { Search, Sparkles, Upload, Users, Filter, X } from 'lucide-react';
import CandidateCard from '../components/CandidateCard';
import { listCandidates } from '../services/candidateApi';
import Loading from '../components/Loading';

const POPULAR_SKILLS = ['All', 'Python', 'React', 'FastAPI', 'Docker', 'PostgreSQL', 'TypeScript', 'Kubernetes'];

export default function Candidates() {
  const [candidates, setCandidates] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedSkill, setSelectedSkill] = useState('All');
  const [isSampleData, setIsSampleData] = useState(false);

  const fetchCandidates = async () => {
    setLoading(true);
    try {
      const res = await listCandidates();
      const items = res.data?.items || [];
      setCandidates(items);
      setIsSampleData(Boolean(res.data?.is_fallback || items.some((c) => c.is_sample)));
    } catch (err) {
      console.error('Failed to load candidates:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCandidates();
  }, []);

  // Filter candidates by search term and selected skill pill
  const filteredCandidates = useMemo(() => {
    return candidates.filter((candidate) => {
      const q = searchQuery.trim().toLowerCase();
      const matchesSearch =
        !q ||
        candidate.name.toLowerCase().includes(q) ||
        candidate.email.toLowerCase().includes(q) ||
        (candidate.role && candidate.role.toLowerCase().includes(q)) ||
        (candidate.summary && candidate.summary.toLowerCase().includes(q)) ||
        (candidate.skills && candidate.skills.some((s) => (typeof s === 'string' ? s : s.name || '').toLowerCase().includes(q)));

      const matchesSkill =
        selectedSkill === 'All' ||
        (candidate.skills &&
          candidate.skills.some((s) => {
            const skillName = typeof s === 'string' ? s : s.name || '';
            return skillName.toLowerCase() === selectedSkill.toLowerCase();
          }));

      return matchesSearch && matchesSkill;
    });
  }, [candidates, searchQuery, selectedSkill]);

  return (
    <div className="talent-page-container">
      {/* ── Page Header ────────────────────────────────────────── */}
      <div className="talent-page-header">
        <div className="talent-header-left">
          <div className="talent-header-badge">
            <Users size={14} />
            <span>Talent Pool Directory</span>
          </div>
          <h1 className="talent-page-title">Candidates</h1>
          <p className="talent-page-subtitle">
            Browse parsed candidate profiles, extracted skills, work history, and match scores.
          </p>
        </div>

        <div className="talent-header-actions">
          <Link to="/upload" className="btn-clerk-primary">
            <Upload size={16} />
            <span>Upload Resume</span>
          </Link>
        </div>
      </div>

      {/* ── Sample Profiles Banner (if database was empty) ────── */}
      {isSampleData && (
        <div className="talent-demo-notice-banner">
          <div className="notice-icon-box">
            <Sparkles size={18} className="notice-icon" />
          </div>
          <div className="notice-content">
            <strong>Sample Talent Profiles Active</strong>
            <p>
              Your database currently has 0 parsed resumes, so we loaded 5 realistic sample candidates. You can explore their profiles, filter by skills, and test AI job matching.
            </p>
          </div>
          <Link to="/upload" className="notice-action-btn">
            Upload Your Own Resume →
          </Link>
        </div>
      )}

      {/* ── Search & Filter Toolbar ────────────────────────────── */}
      <div className="talent-toolbar">
        <div className="talent-search-wrapper">
          <Search size={16} className="talent-search-icon" />
          <input
            type="text"
            className="talent-search-input"
            placeholder="Search candidates by name, email, skills, or job title..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />
          {searchQuery && (
            <button
              className="talent-search-clear"
              onClick={() => setSearchQuery('')}
              title="Clear search"
            >
              <X size={14} />
            </button>
          )}
        </div>

        <div className="talent-filter-pills-row">
          <div className="filter-label">
            <Filter size={13} />
            <span>Filter by Skill:</span>
          </div>
          <div className="filter-pills-list">
            {POPULAR_SKILLS.map((skill) => (
              <button
                key={skill}
                className={`filter-pill-btn ${selectedSkill === skill ? 'active' : ''}`}
                onClick={() => setSelectedSkill(skill)}
              >
                {skill}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* ── Results Count Bar ──────────────────────────────────── */}
      <div className="talent-results-meta-bar">
        <span>
          Showing <strong>{filteredCandidates.length}</strong> {filteredCandidates.length === 1 ? 'candidate' : 'candidates'}
          {selectedSkill !== 'All' ? ` with skill "${selectedSkill}"` : ''}
          {searchQuery ? ` matching "${searchQuery}"` : ''}
        </span>
      </div>

      {/* ── Candidates Grid or Empty State ─────────────────────── */}
      {loading ? (
        <div className="talent-loading-state">
          <Loading />
        </div>
      ) : filteredCandidates.length > 0 ? (
        <div className="talent-cards-grid">
          {filteredCandidates.map((candidate) => (
            <CandidateCard key={candidate.id} candidate={candidate} />
          ))}
        </div>
      ) : (
        <div className="talent-empty-state">
          <div className="empty-icon-wrap">
            <Users size={32} />
          </div>
          <h3>No matching candidates found</h3>
          <p>
            {searchQuery || selectedSkill !== 'All'
              ? 'Try adjusting your search terms or clearing the skill filter.'
              : 'No candidates currently loaded in the talent pool.'}
          </p>
          {(searchQuery || selectedSkill !== 'All') && (
            <button
              className="btn-clerk-secondary"
              onClick={() => {
                setSearchQuery('');
                setSelectedSkill('All');
              }}
            >
              Clear All Filters
            </button>
          )}
        </div>
      )}
    </div>
  );
}