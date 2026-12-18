"""Pydantic request/response schemas for the interview API."""

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.evaluation import BehaviouralEvaluation, TechnicalEvaluation

Role = Literal[
    "react_developer",
    "frontend_developer",
    "javascript_developer",
    "typescript_developer",
    "full_stack_developer",
    "nodejs_developer",
]
Level = Literal["junior", "intermediate", "senior"]
InterviewType = Literal["technical", "behavioural", "mixed"]
QuestionCount = Literal[5, 10, 15]


class QuestionOut(BaseModel):
    id: str
    role: str
    level: str
    category: Literal["technical", "behavioural"]
    difficulty: str
    question: str
    criteria: list[str]


class InterviewConfig(BaseModel):
    role: Role
    level: Level
    interview_type: InterviewType
    question_count: QuestionCount


class SessionCreated(BaseModel):
    session_id: str
    questions: list[QuestionOut]


class AnswerSubmission(BaseModel):
    question_id: str
    answer_text: str = Field(min_length=1, max_length=20000)
    duration_seconds: int = Field(ge=0, le=7200)


class AnswerOut(BaseModel):
    id: str
    session_id: str
    question_id: str
    question_text: str
    category: str
    answer_text: str
    duration_seconds: int
    evaluation: BehaviouralEvaluation | TechnicalEvaluation | None
    created_at: str


class EvaluationResponse(BaseModel):
    answer: AnswerOut


class SessionOut(BaseModel):
    id: str
    role: str
    level: str
    interview_type: str
    question_count: int
    status: str
    overall_score: float | None
    technical_avg: float | None
    behavioural_avg: float | None
    created_at: str
    completed_at: str | None


class SessionDetail(BaseModel):
    session: SessionOut
    answers: list[AnswerOut]


class StarAverages(BaseModel):
    situation: float
    task: float
    action: float
    result: float


class QuestionScore(BaseModel):
    question_id: str
    question_text: str
    category: str
    overall_score: int
    duration_seconds: int


class SummaryOut(BaseModel):
    session_id: str
    overall_score: float | None
    technical_avg: float | None
    behavioural_avg: float | None
    star_averages: StarAverages | None
    strongest_areas: list[str]
    improvement_areas: list[str]
    question_scores: list[QuestionScore]
    recommended_topics: list[str]


class DashboardStats(BaseModel):
    total_sessions: int
    completed_sessions: int
    average_overall_score: float | None
    best_score: float | None


class SessionsListOut(BaseModel):
    sessions: list[SessionOut]
    stats: DashboardStats