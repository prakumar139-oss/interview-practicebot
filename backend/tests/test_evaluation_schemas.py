"""Tests for behavioural and technical evaluation Pydantic schemas."""

import pytest
from pydantic import ValidationError

from app.schemas.evaluation import (
    BehaviouralEvaluation,
    StarScores,
    TechnicalEvaluation,
    TechnicalScores,
)

VALID_BEHAVIOURAL = {
    "overall_score": 75,
    "category": "behavioural",
    "star_scores": {"situation": 80, "task": 70, "action": 75, "result": 75},
    "communication_clarity": 70,
    "relevance": 80,
    "strengths": ["Clear explanation of the situation"],
    "improvements": ["Explain the measurable result"],
    "missing_points": ["Business impact"],
    "feedback": "Your answer is relevant but needs a stronger result section.",
    "model_answer": "Example answer: ...",
    "recommended_duration_seconds": 120,
}

VALID_TECHNICAL = {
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
    "improvements": ["Add a practical example"],
    "missing_points": ["Error handling"],
    "feedback": "Good start; add examples.",
    "model_answer": "Example answer: ...",
    "recommended_duration_seconds": 150,
}


def test_valid_behavioural_evaluation_parses():
    evaluation = BehaviouralEvaluation.model_validate(VALID_BEHAVIOURAL)
    assert evaluation.overall_score == 75
    assert evaluation.star_scores.result == 75


def test_valid_technical_evaluation_parses():
    evaluation = TechnicalEvaluation.model_validate(VALID_TECHNICAL)
    assert evaluation.technical_scores.correctness == 70


@pytest.mark.parametrize("score", [-1, 101])
def test_scores_out_of_range_rejected(score):
    data = dict(VALID_BEHAVIOURAL)
    data["overall_score"] = score
    with pytest.raises(ValidationError):
        BehaviouralEvaluation.model_validate(data)


def test_star_score_out_of_range_rejected():
    data = dict(VALID_BEHAVIOURAL)
    data["star_scores"] = {"situation": 150, "task": 70, "action": 75, "result": 75}
    with pytest.raises(ValidationError):
        BehaviouralEvaluation.model_validate(data)


def test_behavioural_requires_star_scores():
    data = {k: v for k, v in VALID_BEHAVIOURAL.items() if k != "star_scores"}
    with pytest.raises(ValidationError):
        BehaviouralEvaluation.model_validate(data)


def test_technical_rejects_star_scores():
    data = dict(VALID_TECHNICAL)
    data["star_scores"] = {"situation": 80, "task": 70, "action": 75, "result": 75}
    with pytest.raises(ValidationError):
        TechnicalEvaluation.model_validate(data)


def test_wrong_category_rejected():
    data = dict(VALID_BEHAVIOURAL)
    data["category"] = "technical"
    with pytest.raises(ValidationError):
        BehaviouralEvaluation.model_validate(data)


def test_recommended_duration_must_be_positive():
    data = dict(VALID_TECHNICAL)
    data["recommended_duration_seconds"] = 0
    with pytest.raises(ValidationError):
        TechnicalEvaluation.model_validate(data)


def test_star_scores_model_bounds():
    with pytest.raises(ValidationError):
        StarScores(situation=0, task=-5, action=75, result=75)
    with pytest.raises(ValidationError):
        TechnicalScores(
            correctness=70,
            conceptual_understanding=60,
            explanation_quality=55,
            practical_examples=50,
            completeness=65,
            best_practices=200,
        )