import sys
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT_DIR / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from recommendation import RecommendationEngine


def test_recommendation_returns_top_three_matches():
    engine = RecommendationEngine(ROOT_DIR / "data" / "careers.json")

    results = engine.recommend(
        interests=["programming", "technology"],
        skills=["Python", "JavaScript", "APIs"],
        qualification="B.Tech Computer Science",
    )

    assert len(results) == 3
    assert results[0]["career_name"] == "Software Engineer"
    assert results[0]["confidence_score"] > 0
    assert "suggested_courses" in results[0]
    assert "required_skills" in results[0]


def test_recommendation_handles_empty_profile():
    engine = RecommendationEngine(ROOT_DIR / "data" / "careers.json")

    results = engine.recommend()

    assert len(results) == 3
    assert all(item["confidence_score"] == 0 for item in results)
