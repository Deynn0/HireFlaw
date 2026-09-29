import React, { useEffect, useState, useMemo, useRef } from 'react';
import { Link } from 'react-router-dom';
import {
  Search,
  Sparkles,
  Upload,
  Users,
  Filter,
  X,
  Check,
  ChevronDown,
  ChevronUp,
  Plus,
} from 'lucide-react';
import CandidateCard from '../components/CandidateCard';
import { listCandidates } from '../services/candidateApi';
import { listSkills } from '../services/skillApi';
import Loading from '../components/Loading';

// Comprehensive catalog of standard industry skills
const CURATED_TECH_SKILLS = [
  // Languages
  'Python',
  'JavaScript',
  'TypeScript',
  'Java',
  'Go',
  'Rust',
  'C++',
  'C#',
  'SQL',
  'HTML',
  'CSS',
  'Ruby',
  'PHP',
  // Frameworks & Libraries
  'React',
  'FastAPI',
  'Node.js',
  'Next.js',
  'Vue',
  'Angular',
  'Django',
  'Flask',
  'Spring Boot',
  'Tailwind CSS',
  'GraphQL',
  'REST APIs',
  'Vite',
  'Express',
  'Redux',
  // Cloud, Infra & DevOps
  'Docker',
  'Kubernetes',
  'AWS',
  'GCP',
  'Azure',
  'Terraform',
  'CI/CD',
  'Git',
  'Linux',
  'Microservices',
  'Monitoring',
  'Celery',
  // Databases & Data Stores
  'PostgreSQL',
  'Redis',
  'MongoDB',
  'MySQL',
  'Elasticsearch',
  'Vector DBs',
  'SQLite',
  // AI, Data Science & Machine Learning
  'PyTorch',
  'TensorFlow',
  'LangChain',
  'Machine Learning',
  'NLP',
  'Pandas',
  'Deep Learning',
  // Design & Process
  'Figma',
  'Agile',
];

export default function Candidates() {
  const [candidates, setCandidates] = useState([]);
  const [taxonomySkills, setTaxonomySkills] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedSkills, setSelectedSkills] = useState([]);
  const [matchMode, setMatchMode] = useState('any'); // 'any' or 'all'
  const [isSampleData, setIsSampleData] = useState(false);

  // Skill filter search & expand state
  const [skillSearchQuery, setSkillSearchQuery] = useState('');
  const [isDropdownOpen, setIsDropdownOpen] = useState(false);
  const [showAllPills, setShowAllPills] = useState(false);
  const skillDropdownRef = useRef(null);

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

    // Optionally fetch skills from backend taxonomy if available
    listSkills({ page: 1, page_size: 200 })
      .then((res) => {
        const items = res.data?.items || res.data || [];
        if (Array.isArray(items) && items.length > 0) {
          const names = items
            .map((item) => (typeof item === 'string' ? item : item.name))
            .filter(Boolean);
          setTaxonomySkills(names);
        }
      })
      .catch(() => {
        // Backend optional / fallback
      });
  }, []);

  // Close skill search dropdown on click outside
  useEffect(() => {
    const handleClickOutside = (e) => {
      if (skillDropdownRef.current && !skillDropdownRef.current.contains(e.target)) {
        setIsDropdownOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Frequency count of skills across loaded candidates
  const candidateSkillCounts = useMemo(() => {
    const counts = {};
    candidates.forEach((c) => {
      (c.skills || []).forEach((s) => {
        const name = typeof s === 'string' ? s : s?.name || s?.canonical_name;
        if (name && typeof name === 'string' && name.trim()) {
          const lower = name.trim().toLowerCase();
          counts[lower] = (counts[lower] || 0) + 1;
        }
      });
    });
    return counts;
  }, [candidates]);

  // Comprehensive merged skill universe: Candidates' skills + Curated skills + Taxonomy skills
  const allAvailableSkills = useMemo(() => {
    const candidateSkillNames = [];
    candidates.forEach((c) => {
      (c.skills || []).forEach((s) => {
        const name = typeof s === 'string' ? s : s?.name || s?.canonical_name;
        if (name && typeof name === 'string' && name.trim()) {
          candidateSkillNames.push(name.trim());
        }
      });
    });

    // Candidate skills sorted by occurrence count
    const uniqueCandidateSkills = Array.from(new Set(candidateSkillNames)).sort((a, b) => {
      const countA = candidateSkillCounts[a.toLowerCase()] || 0;
      const countB = candidateSkillCounts[b.toLowerCase()] || 0;
      return countB - countA;
    });

    // Merge: candidate skills first, curated tech skills second, taxonomy skills third
    const merged = Array.from(
      new Set([...uniqueCandidateSkills, ...CURATED_TECH_SKILLS, ...taxonomySkills])
    );
    return merged;
  }, [candidates, taxonomySkills, candidateSkillCounts]);

  // Dropdown suggestions based on typing in the skill search box
  const dropdownSuggestions = useMemo(() => {
    const q = skillSearchQuery.trim().toLowerCase();
    if (!q) {
      return allAvailableSkills.slice(0, 16);
    }
    return allAvailableSkills
      .filter((skill) => skill.toLowerCase().includes(q))
      .slice(0, 25);
  }, [allAvailableSkills, skillSearchQuery]);

  // Which pills to display in the main pill bar:
  // When collapsed: top 16 + any currently selected skills (so selected skills are always visible)
  // When expanded: all skills
  const visiblePills = useMemo(() => {
    if (showAllPills) return allAvailableSkills;
    const top16 = allAvailableSkills.slice(0, 16);
    const extraSelected = selectedSkills.filter(
      (skill) => !top16.some((t) => t.toLowerCase() === skill.toLowerCase())
    );
    return [...top16, ...extraSelected];
  }, [allAvailableSkills, showAllPills, selectedSkills]);

  // Toggle selection for a skill
  const toggleSkill = (skill) => {
    setSelectedSkills((prev) => {
      const exists = prev.some((s) => s.toLowerCase() === skill.toLowerCase());
      if (exists) {
        return prev.filter((s) => s.toLowerCase() !== skill.toLowerCase());
      } else {
        return [...prev, skill];
      }
    });
  };

  const handleSelectSkillFromDropdown = (skill) => {
    toggleSkill(skill);
    setSkillSearchQuery('');
    setIsDropdownOpen(false);
  };

  const handleKeyDownSkillInput = (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      const q = skillSearchQuery.trim();
      if (!q) return;
      const exact = dropdownSuggestions.find((s) => s.toLowerCase() === q.toLowerCase());
      if (exact) {
        handleSelectSkillFromDropdown(exact);
      } else {
        toggleSkill(q);
        setSkillSearchQuery('');
        setIsDropdownOpen(false);
      }
    } else if (e.key === 'Escape') {
      setIsDropdownOpen(false);
    }
  };

  // Clear all skill selections
  const clearSkills = () => {
    setSelectedSkills([]);
  };

  // Filter candidates by search term and multi-selected skills
  const filteredCandidates = useMemo(() => {
    return candidates.filter((candidate) => {
      const q = searchQuery.trim().toLowerCase();
      const candidateSkills = (candidate.skills || []).map((s) =>
        (typeof s === 'string' ? s : s?.name || s?.canonical_name || '').toLowerCase()
      );

      const matchesSearch =
        !q ||
        (candidate.name && candidate.name.toLowerCase().includes(q)) ||
        (candidate.email && candidate.email.toLowerCase().includes(q)) ||
        (candidate.role && candidate.role.toLowerCase().includes(q)) ||
        (candidate.summary && candidate.summary.toLowerCase().includes(q)) ||
        candidateSkills.some((s) => s.includes(q));

      let matchesSkill = true;
      if (selectedSkills.length > 0) {
        const lowerSelected = selectedSkills.map((s) => s.toLowerCase());
        if (matchMode === 'all') {
          // Candidate must have ALL selected skills
          matchesSkill = lowerSelected.every((sel) => candidateSkills.includes(sel));
        } else {
          // Candidate must have AT LEAST ONE of the selected skills
          matchesSkill = lowerSelected.some((sel) => candidateSkills.includes(sel));
        }
      }

      return matchesSearch && matchesSkill;
    });
  }, [candidates, searchQuery, selectedSkills, matchMode]);

  return (
    <div className="talent-page-container">
      {/* ── Page Header ────────────────────────────────────────── */}
      <div className="talent-page-header">
        <div className="talent-header-left">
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

          {/* Inline Skill Search & Add Dropdown */}
          <div className="skill-search-wrapper" ref={skillDropdownRef}>
            <div className="skill-search-box">
              <Search size={13} color="#71717a" />
              <input
                type="text"
                className="skill-search-input"
                placeholder="Find or add skill..."
                value={skillSearchQuery}
                onChange={(e) => {
                  setSkillSearchQuery(e.target.value);
                  setIsDropdownOpen(true);
                }}
                onFocus={() => setIsDropdownOpen(true)}
                onKeyDown={handleKeyDownSkillInput}
              />
              {skillSearchQuery && (
                <button
                  type="button"
                  style={{
                    border: 'none',
                    background: 'transparent',
                    cursor: 'pointer',
                    padding: 0,
                    display: 'flex',
                    alignItems: 'center',
                  }}
                  onClick={() => setSkillSearchQuery('')}
                  title="Clear skill search"
                >
                  <X size={12} color="#71717a" />
                </button>
              )}
            </div>

            {isDropdownOpen && (
              <div className="skill-dropdown-menu">
                {dropdownSuggestions.length > 0 ? (
                  dropdownSuggestions.map((skill) => {
                    const isSelected = selectedSkills.some(
                      (s) => s.toLowerCase() === skill.toLowerCase()
                    );
                    const count = candidateSkillCounts[skill.toLowerCase()] || 0;
                    return (
                      <button
                        key={skill}
                        type="button"
                        className={`skill-dropdown-item ${isSelected ? 'selected' : ''}`}
                        onClick={() => handleSelectSkillFromDropdown(skill)}
                      >
                        <span>{skill}</span>
                        <span className="skill-dropdown-item-count">
                          {isSelected
                            ? '✓ Selected'
                            : count > 0
                            ? `${count} ${count === 1 ? 'candidate' : 'candidates'}`
                            : ''}
                        </span>
                      </button>
                    );
                  })
                ) : (
                  <div style={{ padding: '0.5rem', fontSize: '0.75rem', color: '#71717a', textAlign: 'center' }}>
                    No preset skills found
                  </div>
                )}

                {skillSearchQuery.trim() &&
                  !dropdownSuggestions.some(
                    (s) => s.toLowerCase() === skillSearchQuery.trim().toLowerCase()
                  ) && (
                    <button
                      type="button"
                      className="skill-dropdown-add-custom"
                      onClick={() => {
                        toggleSkill(skillSearchQuery.trim());
                        setSkillSearchQuery('');
                        setIsDropdownOpen(false);
                      }}
                    >
                      <Plus size={13} />
                      <span>Add "{skillSearchQuery.trim()}" to filter</span>
                    </button>
                  )}
              </div>
            )}
          </div>

          <div className="filter-pills-list">
            <button
              type="button"
              className={`filter-pill-btn ${selectedSkills.length === 0 ? 'active' : ''}`}
              onClick={clearSkills}
              title="Show all candidates without skill filter"
            >
              All
            </button>

            {visiblePills.map((skill) => {
              const isSelected = selectedSkills.some(
                (s) => s.toLowerCase() === skill.toLowerCase()
              );
              const count = candidateSkillCounts[skill.toLowerCase()];
              return (
                <button
                  key={skill}
                  type="button"
                  className={`filter-pill-btn ${isSelected ? 'active' : ''}`}
                  onClick={() => toggleSkill(skill)}
                  title={
                    isSelected
                      ? `Click to remove ${skill}`
                      : `Click to add ${skill} to filter${count ? ` (${count} candidate${count > 1 ? 's' : ''})` : ''}`
                  }
                >
                  {isSelected && <Check size={12} className="pill-check-icon" />}
                  <span>{skill}</span>
                  {count !== undefined && count > 0 && (
                    <span
                      style={{
                        marginLeft: '0.25rem',
                        fontSize: '0.7rem',
                        opacity: isSelected ? 0.9 : 0.6,
                      }}
                    >
                      ({count})
                    </span>
                  )}
                </button>
              );
            })}

            {allAvailableSkills.length > 16 && (
              <button
                type="button"
                className="filter-expand-btn"
                onClick={() => setShowAllPills(!showAllPills)}
                title={showAllPills ? 'Show fewer skill pills' : `Show all ${allAvailableSkills.length} skills`}
              >
                {showAllPills ? (
                  <>
                    <ChevronUp size={13} />
                    <span>Show Less</span>
                  </>
                ) : (
                  <>
                    <ChevronDown size={13} />
                    <span>+ {allAvailableSkills.length - 16} more skills</span>
                  </>
                )}
              </button>
            )}

            {selectedSkills.length > 0 && (
              <button
                type="button"
                className="filter-clear-btn"
                onClick={clearSkills}
                title="Clear all selected skill filters"
              >
                <X size={12} />
                <span>Clear ({selectedSkills.length})</span>
              </button>
            )}
          </div>

          {selectedSkills.length >= 2 && (
            <div className="talent-match-mode-toggle" title="Filter condition for multiple skills">
              <span className="match-mode-label">Match:</span>
              <button
                type="button"
                className={`match-mode-btn ${matchMode === 'any' ? 'active' : ''}`}
                onClick={() => setMatchMode('any')}
                title="Show candidates that have ANY of the selected skills"
              >
                Any (OR)
              </button>
              <button
                type="button"
                className={`match-mode-btn ${matchMode === 'all' ? 'active' : ''}`}
                onClick={() => setMatchMode('all')}
                title="Show candidates that have ALL selected skills"
              >
                All (AND)
              </button>
            </div>
          )}
        </div>
      </div>

      {/* ── Results Count Bar ──────────────────────────────────── */}
      <div className="talent-results-meta-bar">
        <span>
          Showing <strong>{filteredCandidates.length}</strong> {filteredCandidates.length === 1 ? 'candidate' : 'candidates'}
          {selectedSkills.length > 0 && (
            <>
              {' '}with {matchMode === 'all' ? 'all' : 'any'} of:{' '}
              {selectedSkills.map((skill) => (
                <span key={skill} className="active-filter-badge">
                  {skill}
                  <button
                    type="button"
                    onClick={() => toggleSkill(skill)}
                    className="active-filter-remove"
                    title={`Remove ${skill}`}
                  >
                    <X size={11} />
                  </button>
                </span>
              ))}
            </>
          )}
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
            <CandidateCard
              key={candidate.id}
              candidate={candidate}
              highlightSkills={selectedSkills}
            />
          ))}
        </div>
      ) : (
        <div className="talent-empty-state">
          <div className="empty-icon-wrap">
            <Users size={32} />
          </div>
          <h3>No matching candidates found</h3>
          <p>
            {searchQuery || selectedSkills.length > 0
              ? 'Try adjusting your search terms or clearing the skill filter.'
              : 'No candidates currently loaded in the talent pool.'}
          </p>
          {(searchQuery || selectedSkills.length > 0) && (
            <button
              className="btn-clerk-secondary"
              onClick={() => {
                setSearchQuery('');
                setSelectedSkills([]);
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