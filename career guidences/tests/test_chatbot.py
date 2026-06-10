import sys
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT_DIR / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from chatbot import CareerChatbot
from recommendation import RecommendationEngine


def make_bot():
    engine = RecommendationEngine(ROOT_DIR / "data" / "careers.json")
    return CareerChatbot(engine)


def test_chatbot_guides_user_through_profile_and_recommends():
    bot = make_bot()
    session_id = "test-session"

    first = bot.respond("hello", session_id)
    assert "qualification" in first["response"].lower()

    second = bot.respond("B.Tech Computer Science", session_id)
    assert second["step"] == "interests"

    third = bot.respond("programming and technology", session_id)
    assert third["step"] == "skills"

    fourth = bot.respond("Python, JavaScript, APIs", session_id)
    assert fourth["step"] == "goals"

    final = bot.respond("I want to build useful software", session_id)
    assert final["step"] == "recommend"
    assert len(final["recommendations"]) == 3
    assert "Software Engineer" in final["response"]


def test_chatbot_reset_restarts_context():
    bot = make_bot()
    session_id = "reset-session"
    bot.respond("hello", session_id)
    result = bot.respond("reset", session_id)

    assert result["step"] == "qualification"
    assert "start fresh" in result["response"].lower()
