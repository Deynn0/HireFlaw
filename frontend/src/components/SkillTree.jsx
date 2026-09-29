import React, { useState, useEffect } from 'react';
import {
  ChevronDown,
  Layers,
  Code2,
  Cloud,
  Database,
  ShieldCheck,
  Cpu,
  Boxes,
  Compass
} from 'lucide-react';

const DOMAIN_ICONS = {
  'Software Engineering': Code2,
  'Cloud & DevOps': Cloud,
  'Data Science & AI': Cpu,
  'Databases & Storage': Database,
  'Cybersecurity & Identity': ShieldCheck,
  'Architecture, Testing & Quality': Boxes,
};

export default function SkillTree({
  domains = [],
  skills = [],
  onSelectSkill,
  searchQuery = '',
  expandedAll = true
}) {
  const [openDomains, setOpenDomains] = useState({});

  // Auto-expand all when domains load or expandedAll toggle changes
  useEffect(() => {
    const nextState = {};
    domains.forEach((d) => {
      nextState[d.domain] = expandedAll;
    });
    setOpenDomains(nextState);
  }, [domains, expandedAll]);

  const toggleDomain = (domainName) => {
    setOpenDomains((prev) => ({
      ...prev,
      [domainName]: !prev[domainName],
    }));
  };

  const q = searchQuery.toLowerCase().trim();

  // If hierarchy tree is not provided, group skills array by domain/category
  const resolvedDomains = React.useMemo(() => {
    if (domains && domains.length > 0) return domains;

    const map = {};
    skills.forEach((s) => {
      const d = s.domain || 'General Engineering';
      const c = s.category || 'General';
      if (!map[d]) map[d] = {};
      if (!map[d][c]) map[d][c] = [];
      map[d][c].push(s);
    });

    return Object.entries(map).map(([domain, subObj]) => ({
      domain,
      count: Object.values(subObj).reduce((acc, arr) => acc + arr.length, 0),
      subdomains: Object.entries(subObj).map(([subdomain, skillList]) => ({
        subdomain,
        count: skillList.length,
        skills: skillList,
      })),
    }));
  }, [domains, skills]);

  if (!resolvedDomains || resolvedDomains.length === 0) {
    return (
      <div className="tax-empty-state">
        <div className="empty-icon-wrap">
          <Layers size={28} />
        </div>
        <h3>No Skills in Taxonomy</h3>
        <p>The skill taxonomy catalog is currently empty or indexing.</p>
      </div>
    );
  }

  return (
    <div className="tax-tree-container">
      {resolvedDomains.map((dom) => {
        // Filter by search query if present
        const filteredSubdomains = dom.subdomains
          .map((sub) => {
            const matchedSkills = sub.skills.filter((s) => {
              if (!q) return true;
              const nameMatch = s.name.toLowerCase().includes(q);
              const aliasMatch = (s.aliases || []).some((a) => a.toLowerCase().includes(q));
              const descMatch = (s.description || '').toLowerCase().includes(q);
              return nameMatch || aliasMatch || descMatch;
            });
            return {
              ...sub,
              skills: matchedSkills,
            };
          })
          .filter((sub) => sub.skills.length > 0);

        if (q && filteredSubdomains.length === 0) {
          return null;
        }

        const isExpanded = openDomains[dom.domain] ?? true;
        const IconComponent = DOMAIN_ICONS[dom.domain] || Compass;
        const totalVisibleSkills = filteredSubdomains.reduce((acc, s) => acc + s.skills.length, 0);

        return (
          <div key={dom.domain} className="tax-domain-block">
            <div
              className="tax-domain-header"
              onClick={() => toggleDomain(dom.domain)}
              role="button"
              tabIndex={0}
            >
              <div className="tax-domain-title-group">
                <div className="tax-domain-icon">
                  <IconComponent size={20} />
                </div>
                <div>
                  <h3 className="tax-domain-name">{dom.domain}</h3>
                </div>
                <span className="tax-domain-badge">
                  {totalVisibleSkills} {totalVisibleSkills === 1 ? 'skill' : 'skills'}
                </span>
              </div>
              <ChevronDown
                size={18}
                className={`tax-domain-chevron ${isExpanded ? 'expanded' : ''}`}
              />
            </div>

            {isExpanded && (
              <div className="tax-subdomains-wrapper">
                {filteredSubdomains.map((sub) => (
                  <div key={sub.subdomain} className="tax-subdomain-group">
                    <div className="tax-subdomain-title">
                      <span>{sub.subdomain}</span>
                      <span className="tax-subdomain-count">({sub.skills.length})</span>
                    </div>

                    <div className="tax-skills-chip-grid">
                      {sub.skills.map((skill) => (
                        <button
                          key={skill.id || skill.name}
                          type="button"
                          className="tax-skill-chip"
                          onClick={() => onSelectSkill && onSelectSkill(skill)}
                          title={skill.description || skill.name}
                        >
                          <span className="tax-skill-name">{skill.name}</span>
                          {skill.taxonomy_id && (
                            <span className="tax-skill-esco-pill">
                              {skill.taxonomy_id.replace('esco:', '')}
                            </span>
                          )}
                          {skill.aliases && skill.aliases.length > 0 && (
                            <span className="tax-skill-alias-pill" title={`Aliases: ${skill.aliases.join(', ')}`}>
                              +{skill.aliases.length}
                            </span>
                          )}
                        </button>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}