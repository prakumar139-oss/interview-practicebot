"""Tests for EvaluationService with a mocked LLMClient."""

import pytest

from app.llm import LLMError, LLMResponseError
from app.schemas.evaluation import BehaviouralEvaluation, TechnicalEvaluation
from app.services.evaluation_service import EvaluationService

BEHAVIOURAL_PAYLOAD = {
    "overall_score": 75,
    "category": "behavioural",
    "star_scores": {"situation": 80, "task": 70, "action": 75, "result": 75},
    "communication_clarity": 70,
    "relevance": 80,
    "strengths": ["Clear situation"],
    "improvements": ["Add measurable result"],
    "missing_points": ["Business impact"],
    "feedback": "Relevant but needs a stronger result.",
    "model_answer": "Example: ...",
    "recommended_duration_seconds": 120,
}

TECHNICAL_PAYLOAD = {
    "overall_score": 60,
    "category": "technical",
    "technical_scores": {
        "correctness": 70,
        "conceptual_understanding": 60,
        "explanation_quality": 55,
        "practical_examples": 50,
        "completeness": 65,
        "best_practices": 60,
    },
    "strengths": ["Correct core concept"],
    "improvements": ["Add examples"],
    "missing_points": ["Error handling"],
    "feedback": "Good start.",
    "model_answer": "Example: ...",
    "recommended_duration_seconds": 150,
}


class FakeLLM:
    """Stand-in for LLMClient returning canned payloads."""

    def __init__(self, payload=None, error: Exception | None = None):
        self.payload = payload
        self.error = error
        self.calls: list[tuple[str, str]] = []

    def complete_json(self, system_prompt: str, user_prompt: str):
        self.calls.append((system_prompt, user_prompt))
        if self.error:
            raise self.error
        return dict(self.payload)


QUESTION = {
    "id": "q-test",
    "question": "Tell me about a time you led a project.",
    "criteria": ["STAR structure", "Measurable result"],
}


def test_behavioural_answer_uses_star_schema():
    llm = FakeLLM(payload=BEHAVIOURAL_PAYLOAD)
    service = EvaluationService(llm=llm)
    result = service.evaluate(
        question=QUESTION, category="behavioural", answer="I led a migration..."
    )
    assert isinstance(result, BehaviouralEvaluation)
    assert result.star_scores.situation == 80
    # system prompt comes from the prompt file, not inline
    assert "STAR" in llm.calls[0][0]


def test_technical_answer_uses_technical_schema():
    llm = FakeLLM(payload=TECHNICAL_PAYLOAD)
    service = EvaluationService(llm=llm)
    result = service.evaluate(
        question=QUESTION, category="technical", answer="useMemo memoises values..."
    )
    assert isinstance(result, TechnicalEvaluation)
    assert result.technical_scores.correctness == 70


def test_user_prompt_contains_question_and_answer():
    llm = FakeLLM(payload=BEHAVIOURAL_PAYLOAD)
    service = EvaluationService(llm=llm)
    service.evaluate(question=QUESTION, category="behavioural", answer="MY UNIQUE ANSWER TEXT")
    _, user_prompt = llm.calls[0]
    assert "led a project" in user_prompt
    assert "MY UNIQUE ANSWER TEXT" in user_prompt
    assert "STAR structure" in user_prompt  # criteria included


def test_schema_mismatch_raises_response_error():
    bad = dict(BEHAVIOURAL_PAYLOAD)
    bad["star_scores"] = {"situation": 999, "task": 0, "action": 0, "result": 0}
    llm = FakeLLM(payload=bad)
    service = EvaluationService(llm=llm)
    with pytest.raises(LLMResponseError):
        service.evaluate(question=QUESTION, category="behavioural", answer="...")


def test_wrong_category_in_payload_raises_response_error():
    bad = dict(TECHNICAL_PAYLOAD)
    bad["category"] = "behavioural"
    llm = FakeLLM(payload=bad)
    service = EvaluationService(llm=llm)
    with pytest.raises(LLMResponseError):
        service.evaluate(question=QUESTION, category="technical", answer="...")


def test_provider_error_propagates():
    llm = FakeLLM(error=LLMError("provider down"))
    service = EvaluationService(llm=llm)
    with pytest.raises(LLMError):
        service.evaluate(question=QUESTION, category="technical", answer="...")


def test_unknown_category_rejected():
    service = EvaluationService(llm=FakeLLM(payload=BEHAVIOURAL_PAYLOAD))
    with pytest.raises(ValueError):
        service.evaluate(question=QUESTION, category="philosophy", answer="...")