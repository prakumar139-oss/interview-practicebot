"""Orchestrates AI answer evaluation with schema validation."""

from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from app import prompts
from app.llm import LLMClient, LLMResponseError
from app.schemas.evaluation import BehaviouralEvaluation, TechnicalEvaluation


class EvaluationService:
    def __init__(self, llm: LLMClient | None = None):
        self._llm = llm or LLMClient()

    def evaluate(self, question: dict[str, Any], category: str, answer: str) -> Any:
        if category == "behavioural":
            builder, schema = prompts.behavioural_user_prompt, BehaviouralEvaluation
        elif category == "technical":
            builder, schema = prompts.technical_user_prompt, TechnicalEvaluation
        else:
            raise ValueError(f"Unknown question category: {category}")

        payload = self._llm.complete_json(
            prompts.system_prompt(),
            builder(question["question"], question.get("criteria", []), answer),
        )

        try:
            return schema.model_validate(payload)
        except ValidationError as exc:
            raise LLMResponseError(
                f"Model output did not match the {category} evaluation schema."
            ) from exc