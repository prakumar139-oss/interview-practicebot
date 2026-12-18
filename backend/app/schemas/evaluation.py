"""Pydantic schemas for AI answer evaluations."""

from typing import Literal

from pydantic import BaseModel, Field


class StarScores(BaseModel):
    situation: int = Field(ge=0, le=100)
    task: int = Field(ge=0, le=100)
    action: int = Field(ge=0, le=100)
    result: int = Field(ge=0, le=100)


class TechnicalScores(BaseModel):
    correctness: int = Field(ge=0, le=100)
    conceptual_understanding: int = Field(ge=0, le=100)
    explanation_quality: int = Field(ge=0, le=100)
    practical_examples: int = Field(ge=0, le=100)
    completeness: int = Field(ge=0, le=100)
    best_practices: int = Field(ge=0, le=100)


class EvaluationBase(BaseModel):
    model_config = {"extra": "forbid"}

    overall_score: int = Field(ge=0, le=100)
    strengths: list[str] = Field(default_factory=list)
    improvements: list[str] = Field(default_factory=list)
    missing_points: list[str] = Field(default_factory=list)
    feedback: str
    model_answer: str
    recommended_duration_seconds: int = Field(gt=0)


class BehaviouralEvaluation(EvaluationBase):
    category: Literal["behavioural"]
    star_scores: StarScores
    communication_clarity: int = Field(ge=0, le=100)
    relevance: int = Field(ge=0, le=100)


class TechnicalEvaluation(EvaluationBase):
    category: Literal["technical"]
    technical_scores: TechnicalScores


Evaluation = BehaviouralEvaluation | TechnicalEvaluation