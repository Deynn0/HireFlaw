"""Unit tests for matching scorers."""
import pytest

from app.agents.matcher.experience_scorer import ExperienceScorer
from app.agents.matcher.gap_analyzer import GapAnalyzer
from app.agents.matcher.weighted_scorer import WeightedScorer


def test_experience_perfect_match():
    scorer = ExperienceScorer()
    score = scorer.score({'years_experience': 5}, {'min_experience_years': 5})
    assert score == 1.0

def test_experience_under():
    scorer = ExperienceScorer()
    score = scorer.score({'years_experience': 2}, {'min_experience_years': 5})
    assert score == pytest.approx(0.4)

def test_weighted_scorer_clamp():
    ws = WeightedScorer()
    score = ws.compute(1.0, 1.0, 1.0, 1.0, {'skills': 0.5, 'experience': 0.25, 'education': 0.1, 'semantic': 0.15})
    assert 0.0 <= score <= 1.0

def test_gap_analyzer_all_present():
    ga = GapAnalyzer()
    skills = [{'skill_id': 'sk-001'}, {'skill_id': 'sk-002'}]
    required = [{'skill_id': 'sk-001'}, {'skill_id': 'sk-002'}]
    result = ga.analyze(skills, required)
    assert result['coverage'] == 1.0
    assert result['missing'] == []