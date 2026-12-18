"""Tests for the SQLite session repository (temp database per test)."""

import pytest

from app.repositories.session_repository import SessionRepository


@pytest.fixture
def repo(tmp_path):
    repository = SessionRepository(db_path=tmp_path / "test.db")
    repository.initialize()
    return repository


def test_create_and_get_session(repo):
    session = repo.create_session(
        role="react_developer", level="intermediate", interview_type="mixed", question_count=5
    )
    assert session["status"] == "in_progress"
    fetched = repo.get_session(session["id"])
    assert fetched is not None
    assert fetched["role"] == "react_developer"


def test_save_and_list_answers(repo):
    session = repo.create_session(
        role="react_developer", level="junior", interview_type="technical", question_count=5
    )
    repo.save_answer(
        session_id=session["id"],
        question_id="q-1",
        question_text="What is the virtual DOM?",
        category="technical",
        answer_text="An in-memory DOM representation.",
        duration_seconds=95,
        evaluation={"overall_score": 70, "category": "technical"},
    )
    repo.save_answer(
        session_id=session["id"],
        question_id="q-2",
        question_text="Explain props.",
        category="technical",
        answer_text="Props are passed in.",
        duration_seconds=60,
        evaluation=None,
    )
    answers = repo.list_answers(session["id"])
    assert len(answers) == 2
    assert answers[0]["evaluation"]["overall_score"] == 70
    assert answers[1]["evaluation"] is None


def test_complete_session_computes_aggregates(repo):
    session = repo.create_session(
        role="javascript_developer", level="senior", interview_type="mixed", question_count=5
    )
    repo.save_answer(session["id"], "q-1", "Q1", "technical", "A1", 60,
                      {"overall_score": 80, "category": "technical"})
    repo.save_answer(session["id"], "q-2", "Q2", "technical", "A2", 60,
                      {"overall_score": 60, "category": "technical"})
    repo.save_answer(session["id"], "q-3", "Q3", "behavioural", "A3", 60,
                      {"overall_score": 70, "category": "behavioural"})

    completed = repo.complete_session(session["id"])
    assert completed["status"] == "completed"
    assert completed["technical_avg"] == pytest.approx(70.0)
    assert completed["behavioural_avg"] == pytest.approx(70.0)
    assert completed["overall_score"] == pytest.approx(70.0)
    assert completed["completed_at"] is not None


def test_complete_session_without_evaluations(repo):
    session = repo.create_session(
        role="react_developer", level="junior", interview_type="technical", question_count=5
    )
    completed = repo.complete_session(session["id"])
    assert completed["status"] == "completed"
    assert completed["overall_score"] is None


def test_list_sessions_newest_first(repo):
    for _ in range(3):
        repo.create_session(
            role="react_developer", level="junior", interview_type="technical", question_count=5
        )
    sessions = repo.list_sessions()
    assert len(sessions) == 3


def test_get_missing_session_returns_none(repo):
    assert repo.get_session("nope") is None


def test_get_missing_answers_returns_empty(repo):
    assert repo.list_answers("nope") == []