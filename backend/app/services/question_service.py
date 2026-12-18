"""Question bank loading and deterministic question selection."""

from __future__ import annotations

import random
from typing import Any

VALID_ROLES = {
    "react_developer",
    "frontend_developer",
    "javascript_developer",
    "typescript_developer",
    "full_stack_developer",
    "nodejs_developer",
}
VALID_LEVELS = {"junior", "intermediate", "senior"}
VALID_INTERVIEW_TYPES = {"technical", "behavioural", "mixed"}
VALID_COUNTS = {5, 10, 15}


class QuestionSelectionError(ValueError):
    """Raised when the requested interview configuration cannot be served."""


class QuestionService:
    def __init__(self, bank: dict[str, Any] | None = None, seed: int | None = None):
        if bank is None:
            from app.config import get_settings

            import json

            bank = json.loads(get_settings().question_bank_path.read_text())
        self._questions: list[dict[str, Any]] = bank["questions"]
        self._rng = random.Random(seed)

    def available_roles(self) -> list[str]:
        return sorted({q["role"] for q in self._questions} & VALID_ROLES)

    def all_questions(self) -> list[dict[str, Any]]:
        return list(self._questions)

    @staticmethod
    def _to_out(question: dict[str, Any]) -> dict[str, Any]:
        return {
            "id": question["id"],
            "role": question["role"],
            "level": question["level"],
            "category": question["category"],
            "difficulty": question["difficulty"],
            "question": question["question"],
            "criteria": question["criteria"],
        }

    def select(
        self, role: str, level: str, interview_type: str, count: int
    ) -> list[dict[str, Any]]:
        if role not in VALID_ROLES:
            raise QuestionSelectionError(f"Unknown role: {role}")
        if level not in VALID_LEVELS:
            raise QuestionSelectionError(f"Unknown level: {level}")
        if interview_type not in VALID_INTERVIEW_TYPES:
            raise QuestionSelectionError(f"Unknown interview type: {interview_type}")
        if count not in VALID_COUNTS:
            raise QuestionSelectionError(f"Invalid question count: {count}")

        pool = [
            q
            for q in self._questions
            if q["role"] == role and q["level"] == level and self._matches_type(q, interview_type)
        ]
        if not pool:
            raise QuestionSelectionError(
                f"No questions for role={role}, level={level}, type={interview_type}"
            )

        self._rng.shuffle(pool)
        selected = self._select_balanced(pool, interview_type, count)
        return [self._to_out(q) for q in selected]

    @staticmethod
    def _select_balanced(
        pool: list[dict[str, Any]], interview_type: str, count: int
    ) -> list[dict[str, Any]]:
        """Pick up to `count` questions, balancing categories for mixed interviews.

        A purely random draw can produce a mixed interview with no behavioural
        (or no technical) questions when one category is small. To keep mixed
        interviews representative, reserve at least one slot per category when
        the pool contains both, then fill the rest randomly.
        """
        if interview_type != "mixed" or len(pool) <= count:
            return pool[:count]

        technical = [q for q in pool if q["category"] == "technical"]
        behavioural = [q for q in pool if q["category"] == "behavioural"]
        if not technical or not behavioural:
            return pool[:count]

        selected = [technical[0], behavioural[0]]
        remaining = [q for q in pool if q not in selected]
        selected.extend(remaining[: max(0, count - len(selected))])
        return selected[:count]

    @staticmethod
    def _matches_type(question: dict[str, Any], interview_type: str) -> bool:
        if interview_type == "mixed":
            return question["category"] in {"technical", "behavioural"}
        return question["category"] == interview_type