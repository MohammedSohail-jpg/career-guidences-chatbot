from __future__ import annotations

import json
import re
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CAREERS_PATH = BASE_DIR / "data" / "careers.json"


class RecommendationEngine:
    def __init__(self, careers_path: str | Path = DEFAULT_CAREERS_PATH):
        self.careers_path = Path(careers_path)
        self.careers = self.load_json(self.careers_path)

    @staticmethod
    def load_json(path: str | Path) -> list[dict]:
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"Data file not found: {path}")
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, list):
            raise ValueError(f"Expected a list in {path}")
        return data

    @staticmethod
    def normalize_terms(value: str | list[str] | None) -> set[str]:
        if not value:
            return set()
        if isinstance(value, list):
            raw = " ".join(str(item) for item in value)
        else:
            raw = str(value)
        words = re.split(r"[,;/|]|\band\b|\bor\b|\n", raw.lower())
        return {word.strip() for word in words if word.strip()}

    @staticmethod
    def token_set(values: list[str] | str | None) -> set[str]:
        terms = RecommendationEngine.normalize_terms(values)
        tokens: set[str] = set()
        for term in terms:
            tokens.add(term)
            tokens.update(part for part in re.split(r"[\s+-]+", term) if part)
        return tokens

    def recommend(
        self,
        interests: str | list[str] | None = None,
        skills: str | list[str] | None = None,
        qualification: str | None = None,
        top_n: int = 3,
    ) -> list[dict]:
        interest_tokens = self.token_set(interests)
        skill_tokens = self.token_set(skills)
        qualification_tokens = self.token_set(qualification)
        scored: list[dict] = []

        for career in self.careers:
            career_interest_tokens = self.token_set(career.get("interests", []))
            career_skill_tokens = self.token_set(career.get("required_skills", []))
            career_qualification_tokens = self.token_set(career.get("qualifications", []))

            interest_score = self._overlap_score(interest_tokens, career_interest_tokens)
            skill_score = self._overlap_score(skill_tokens, career_skill_tokens)
            qualification_score = self._overlap_score(qualification_tokens, career_qualification_tokens)

            weighted_score = (interest_score * 0.45) + (skill_score * 0.35) + (qualification_score * 0.20)

            if not interest_tokens and not skill_tokens and not qualification_tokens:
                weighted_score = 0

            confidence = round(min(weighted_score, 1.0) * 100, 2)
            matched_interests = sorted(interest_tokens.intersection(career_interest_tokens))
            matched_skills = sorted(skill_tokens.intersection(career_skill_tokens))
            matched_qualifications = sorted(qualification_tokens.intersection(career_qualification_tokens))

            scored.append(
                {
                    "career_name": career["career_name"],
                    "confidence_score": confidence,
                    "why": self._build_reason(career, matched_interests, matched_skills, matched_qualifications),
                    "suggested_courses": career.get("courses", []),
                    "required_skills": career.get("required_skills", []),
                    "description": career.get("description", ""),
                    "matches": {
                        "interests": matched_interests,
                        "skills": matched_skills,
                        "qualification": matched_qualifications,
                    },
                }
            )

        scored.sort(key=lambda item: item["confidence_score"], reverse=True)
        return scored[:top_n]

    @staticmethod
    def _overlap_score(user_tokens: set[str], career_tokens: set[str]) -> float:
        if not user_tokens:
            return 0.0
        matches = user_tokens.intersection(career_tokens)
        return len(matches) / max(len(user_tokens), 1)

    @staticmethod
    def _build_reason(
        career: dict,
        matched_interests: list[str],
        matched_skills: list[str],
        matched_qualifications: list[str],
    ) -> str:
        reasons: list[str] = []
        if matched_interests:
            reasons.append(f"your interests in {', '.join(matched_interests)}")
        if matched_skills:
            reasons.append(f"your skills in {', '.join(matched_skills)}")
        if matched_qualifications:
            reasons.append(f"your qualification background ({', '.join(matched_qualifications)})")

        if reasons:
            return f"{career['career_name']} fits because it aligns with " + " and ".join(reasons) + "."
        return f"{career['career_name']} may be worth exploring based on your profile and growth goals."


def get_recommendations(profile: dict, top_n: int = 3) -> list[dict]:
    engine = RecommendationEngine()
    return engine.recommend(
        interests=profile.get("interests"),
        skills=profile.get("skills"),
        qualification=profile.get("qualification"),
        top_n=top_n,
    )
