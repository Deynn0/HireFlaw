import React, { useEffect, useState } from 'react';
import SkillTree from '../components/SkillTree';
import { listSkills } from '../services/skillApi';

export default function SkillTaxonomy() {
  const [skills, setSkills] = useState([]);
  useEffect(() => {
    listSkills().then(r => setSkills(r.data.items || [])).catch(() => {});
  }, []);
  return (
    <div className="page">
      <h1 className="page-title">Skill Taxonomy</h1>
      <SkillTree skills={skills} />
    </div>
  );
}