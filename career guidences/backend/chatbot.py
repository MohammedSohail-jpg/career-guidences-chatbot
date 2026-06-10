from __future__ import annotations

import re
from dataclasses import dataclass, field

from recommendation import RecommendationEngine


GREETING_WORDS = {"hi", "hello", "hey", "good morning", "good afternoon", "good evening"}
RESET_WORDS = {"restart", "reset", "start over", "clear"}


@dataclass
class ConversationState:
    step: str = "greet"
    profile: dict = field(default_factory=lambda: {"name": "Student", "qualification": "", "interests": [], "skills": [], "goals": ""})


class CareerChatbot:
    def __init__(self, recommendation_engine: RecommendationEngine):
        self.recommendation_engine = recommendation_engine
        self.sessions: dict[str, ConversationState] = {}

    def respond(self, message: str, session_id: str = "default") -> dict:
        clean_message = message.strip()
        state = self.sessions.setdefault(session_id, ConversationState())

        if clean_message.lower() in RESET_WORDS:
            state = ConversationState()
            state.step = "qualification"
            self.sessions[session_id] = state
            return self._payload(
                "No problem. Let's start fresh. What is your current qualification?",
                state,
            )

        if state.step == "greet":
            state.step = "qualification"
            greeting = "Hello! I am your career guidance assistant."
            if clean_message.lower() not in GREETING_WORDS:
                state.profile["qualification"] = clean_message
                state.step = "interests"
                return self._payload(
                    f"{greeting} I noted your qualification as {clean_message}. What subjects or fields interest you most?",
                    state,
                )
            return self._payload(f"{greeting} What is your current qualification?", state)

        if state.step == "qualification":
            state.profile["qualification"] = clean_message
            state.step = "interests"
            return self._payload(
                "Great. What are your main interests? You can mention things like programming, AI, biology, design, business, machines, buildings, marketing, or security.",
                state,
            )

        if state.step == "interests":
            state.profile["interests"] = self._split_terms(clean_message)
            state.step = "skills"
            return self._payload(
                "Nice. Which skills do you already have or enjoy using?",
                state,
            )

        if state.step == "skills":
            state.profile["skills"] = self._split_terms(clean_message)
            state.step = "goals"
            return self._payload(
                "Got it. What is your career goal? For example: high salary, research, helping people, starting a business, creative work, or building technology.",
                state,
            )

        if state.step == "goals":
            state.profile["goals"] = clean_message
            state.step = "recommend"
            recommendations = self.recommendation_engine.recommend(
                interests=state.profile["interests"] + self._split_terms(clean_message),
                skills=state.profile["skills"],
                qualification=state.profile["qualification"],
                top_n=3,
            )
            response = self._format_recommendations(recommendations)
            return self._payload(response, state, recommendations)

        recommendations = self.recommendation_engine.recommend(
            interests=state.profile.get("interests", []) + self._split_terms(clean_message),
            skills=state.profile.get("skills", []),
            qualification=state.profile.get("qualification", ""),
            top_n=3,
        )
        response = self._format_recommendations(recommendations)
        return self._payload(response, state, recommendations)

    @staticmethod
    def _split_terms(message: str) -> list[str]:
        parts = re.split(r"[,;/|]|\band\b|\bor\b|\n", message.lower())
        return [part.strip() for part in parts if part.strip()]

    @staticmethod
    def _format_recommendations(recommendations: list[dict]) -> str:
        if not recommendations:
            return "I could not find a strong match yet. Try sharing more about your interests, skills, and qualification."

        lines = ["Here are your top career recommendations:"]
        for index, item in enumerate(recommendations, start=1):
            courses = ", ".join(item["suggested_courses"][:3])
            skills = ", ".join(item["required_skills"][:5])
            lines.append(
                f"{index}. {item['career_name']} ({item['confidence_score']}% confidence)\n"
                f"Why: {item['why']}\n"
                f"Courses: {courses}\n"
                f"Skills to build: {skills}"
            )
        lines.append("You can type new interests or skills anytime, or type reset to restart.")
        return "\n\n".join(lines)

    @staticmethod
    def _payload(response: str, state: ConversationState, recommendations: list[dict] | None = None) -> dict:
        profile = {
            **state.profile,
            "has_profile_data": bool(
                state.profile.get("qualification") or state.profile.get("interests") or state.profile.get("skills")
            ),
        }
        return {
            "response": response,
            "step": state.step,
            "profile": profile,
            "recommendations": recommendations or [],
        }


_default_engine = RecommendationEngine()
_default_bot = CareerChatbot(_default_engine)


def chatbot_response(message: str) -> str:
    return _default_bot.respond(message, session_id="legacy")["response"]
