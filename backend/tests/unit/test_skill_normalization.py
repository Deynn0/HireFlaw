"""Unit tests for skill normalisation."""
import pytest

from app.agents.skill_normalizer.proficiency_estimator import ProficiencyEstimator
from app.agents.skill_normalizer.synonym_mapper import SynonymMapper


def test_proficiency_senior():
    est = ProficiencyEstimator()
    score = est.estimate('Python', 'Senior Python developer with 7 years experience')
    assert score >= 4

def test_proficiency_default():
    est = ProficiencyEstimator()
    score = est.estimate('Go', 'used Go occasionally')
    assert 1 <= score <= 5

@pytest.mark.asyncio
async def test_synonym_mapper_empty_index():
    mapper = SynonymMapper()
    result = await mapper.map('Python')
    assert result is None  # empty index

@pytest.mark.asyncio
async def test_synonym_mapper_exact_match():
    mapper = SynonymMapper()
    mapper.load_index({'python': {'skill_id': 'sk-001', 'canonical_name': 'Python'}})
    result = await mapper.map('Python')
    assert result is not None
    assert result['canonical_name'] == 'Python'