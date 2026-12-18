"""API tests for interview and session routers with a mocked LLM."""

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.llm import LLMError
from app.main import create_app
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
    "feedback": "Needs a stronger result.",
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
    def __init__(self, error: Exception | None = None):
        self.error = error

    def complete_json(self, system_prompt: str, user_prompt: str):
        if self.error:
            raise self.error
        if "BEHAVIOURAL" in user_prompt:
            return dict(BEHAVIOURAL_PAYLOAD)
        return dict(TECHNICAL_PAYLOAD)


@pytest.fixture
def client(tmp_path):
    settings = Settings(
        llm_api_key="test-key",
        database_path=str(tmp_path / "test.db"),
        _env_file=None,
    )
    app = create_app(
        settings=settings,
        llm=FakeLLM(),
        repository_factory=lambda: _repo(settings),
    )
    return TestClient(app)


def _repo(settings):
    from app.repositories.session_repository import SessionRepository

    repo = SessionRepository(settings.database_file)
    repo.initialize()
    return repo


def _start_interview(client, **overrides):
    payload = {
        "role": "react_developer",
        "level": "intermediate",
        "interview_type": "mixed",
        "question_count": 5,
    }
    payload.update(overrides)
    response = client.post("/api/interviews", json=payload)
    assert response.status_code == 200
    return response.json()


def test_create_interview_returns_questions(client):
    body = _start_interview(client)
    assert body["session_id"]
    assert len(body["questions"]) == 5
    assert all(q["role"] == "react_developer" for q in body["questions"])


def test_create_interview_validates_config(client):
    response = client.post(
        "/api/interviews",
        json={
            "role": "cobol_developer",
            "level": "junior",
            "interview_type": "technical",
            "question_count": 5,
        },
    )
    assert response.status_code == 422


def test_submit_answer_returns_evaluation(client):
    body = _start_interview(client, interview_type="technical")
    question = body["questions"][0]
    response = client.post(
        f"/api/interviews/{body['session_id']}/answers",
        json={
            "question_id": question["id"],
            "answer_text": "useMemo memoises computed values between renders.",
            "duration_seconds": 95,
        },
    )
    assert response.status_code == 200
    answer = response.json()["answer"]
    assert answer["evaluation"]["category"] == "technical"
    assert answer["evaluation"]["technical_scores"]["correctness"] == 70
    assert answer["answer_text"].startswith("useMemo")


def test_submit_behavioural_answer_returns_star_scores(client):
    body = _start_interview(client, interview_type="behavioural")
    question = body["questions"][0]
    response = client.post(
        f"/api/interviews/{body['session_id']}/answers",
        json={
            "question_id": question["id"],
            "answer_text": "In my previous role I led a migration...",
            "duration_seconds": 110,
        },
    )
    assert response.status_code == 200
    evaluation = response.json()["answer"]["evaluation"]
    assert evaluation["category"] == "behavioural"
    assert "star_scores" in evaluation


def test_submit_answer_for_unknown_question_fails(client):
    body = _start_interview(client)
    response = client.post(
        f"/api/interviews/{body['session_id']}/answers",
        json={"question_id": "not-a-question", "answer_text": "x", "duration_seconds": 10},
    )
    assert response.status_code == 404


def test_submit_answer_for_unknown_session_fails(client):
    response = client.post(
        "/api/interviews/no-such-session/answers",
        json={"question_id": "q", "answer_text": "x", "duration_seconds": 10},
    )
    assert response.status_code == 404


def test_provider_failure_returns_502_and_preserves_answer(tmp_path):
    settings = Settings(
        llm_api_key="test-key",
        database_path=str(tmp_path / "test.db"),
        _env_file=None,
    )
    app = create_app(
        settings=settings,
        llm=FakeLLM(error=LLMError("provider down")),
        repository_factory=lambda: _repo(settings),
    )
    client = TestClient(app)
    body = _start_interview(client)
    question = body["questions"][0]
    response = client.post(
        f"/api/interviews/{body['session_id']}/answers",
        json={
            "question_id": question["id"],
            "answer_text": "MY IMPORTANT ANSWER",
            "duration_seconds": 60,
        },
    )
    assert response.status_code == 502
    assert "provider" in response.json()["detail"].lower()
    # The answer was not persisted with an evaluation; session still readable
    detail = client.get(f"/api/interviews/{body['session_id']}").json()
    assert detail["answers"] == []


def test_get_session_detail(client):
    body = _start_interview(client, interview_type="technical")
    question = body["questions"][0]
    client.post(
        f"/api/interviews/{body['session_id']}/answers",
        json={"question_id": question["id"], "answer_text": "answer", "duration_seconds": 30},
    )
    detail = client.get(f"/api/interviews/{body['session_id']}").json()
    assert detail["session"]["role"] == "react_developer"
    assert len(detail["answers"]) == 1


def test_summary_after_completing_interview(client):
    body = _start_interview(client, interview_type="mixed")
    for question in body["questions"]:
        client.post(
            f"/api/interviews/{body['session_id']}/answers",
            json={
                "question_id": question["id"],
                "answer_text": "some answer",
                "duration_seconds": 90,
            },
        )
    complete = client.post(f"/api/interviews/{body['session_id']}/complete")
    assert complete.status_code == 200

    summary = client.get(f"/api/interviews/{body['session_id']}/summary").json()
    assert summary["overall_score"] is not None
    assert summary["technical_avg"] is not None
    assert summary["behavioural_avg"] is not None
    assert summary["star_averages"] is not None
    assert len(summary["question_scores"]) == 5
    assert summary["recommended_topics"]


def test_sessions_list_with_stats(client):
    _start_interview(client)
    body = client.get("/api/sessions").json()
    assert body["stats"]["total_sessions"] == 1
    assert body["stats"]["completed_sessions"] == 0
    assert len(body["sessions"]) == 1


def test_unknown_session_404(client):
    assert client.get("/api/interviews/nope").status_code == 404
    assert client.get("/api/interviews/nope/summary").status_code == 404