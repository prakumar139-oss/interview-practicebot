"""Tests for the JSON question bank data and the selection service."""

import json
from collections import Counter

import pytest

from app.config import Settings
from app.services.question_service import QuestionService, QuestionSelectionError

VALID_ROLES = {
    "react_developer",
    "frontend_developer",
    "javascript_developer",
    "typescript_developer",
    "full_stack_developer",
    "nodejs_developer",
}
VALID_LEVELS = {"junior", "intermediate", "senior"}
VALID_CATEGORIES = {"technical", "behavioural"}
VALID_DIFFICULTIES = {"easy", "medium", "hard"}


@pytest.fixture(scope="module")
def bank() -> dict:
    settings = Settings(_env_file=None)
    return json.loads(settings.question_bank_path.read_text())


@pytest.fixture
def service(bank) -> QuestionService:
    return QuestionService(bank=bank)


def test_bank_has_at_least_50_questions(bank):
    assert len(bank["questions"]) >= 50


def test_question_ids_are_unique(bank):
    ids = [q["id"] for q in bank["questions"]]
    assert len(ids) == len(set(ids))


def test_question_texts_are_unique(bank):
    texts = [" ".join(q["question"].lower().split()) for q in bank["questions"]]
    assert len(texts) == len(set(texts))


def test_every_question_has_valid_enums_and_criteria(bank):
    for q in bank["questions"]:
        assert q["role"] in VALID_ROLES, q["id"]
        assert q["level"] in VALID_LEVELS, q["id"]
        assert q["category"] in VALID_CATEGORIES, q["id"]
        assert q["difficulty"] in VALID_DIFFICULTIES, q["id"]
        assert q["question"].strip(), q["id"]
        assert len(q["criteria"]) >= 2, q["id"]


def test_bank_covers_all_roles(bank):
    roles = {q["role"] for q in bank["questions"]}
    assert roles == VALID_ROLES


def test_select_questions_respects_filters(service):
    questions = service.select(
        role="react_developer", level="intermediate", interview_type="technical", count=5
    )
    assert len(questions) == 5
    assert all(q["role"] == "react_developer" for q in questions)
    assert all(q["category"] == "technical" for q in questions)


def test_select_questions_mixed_includes_both_categories(service):
    questions = service.select(
        role="javascript_developer", level="junior", interview_type="mixed", count=10
    )
    categories = {q["category"] for q in questions}
    assert categories == {"technical", "behavioural"}


def test_mixed_selection_is_balanced_across_seeds():
    """A mixed interview must contain both categories regardless of shuffle.

    Regression test: a purely random draw could produce a mixed interview
    with no behavioural questions when one category is small.
    """
    from collections import Counter

    for seed in range(50):
        service = QuestionService(seed=seed)
        questions = service.select(
            role="react_developer",
            level="intermediate",
            interview_type="mixed",
            count=5,
        )
        categories = Counter(q["category"] for q in questions)
        assert categories["behavioural"] >= 1, f"seed {seed}: no behavioural question"
        assert categories["technical"] >= 1, f"seed {seed}: no technical question"


def test_select_questions_returns_actual_count_when_bank_is_smaller(service):
    questions = service.select(
        role="nodejs_developer", level="senior", interview_type="technical", count=15
    )
    # nodejs senior technical has fewer than 15 questions in the bank
    assert 0 < len(questions) < 15


def test_select_questions_without_repeats(service):
    questions = service.select(
        role="frontend_developer", level="senior", interview_type="mixed", count=15
    )
    ids = [q["id"] for q in questions]
    assert len(ids) == len(set(ids))


def test_select_questions_rejects_unknown_role(service):
    with pytest.raises(QuestionSelectionError):
        service.select(role="cobol_developer", level="junior", interview_type="technical", count=5)


def test_select_questions_rejects_invalid_level(service):
    with pytest.raises(QuestionSelectionError):
        service.select(role="react_developer", level="principal", interview_type="technical", count=5)


def test_select_questions_rejects_invalid_type(service):
    with pytest.raises(QuestionSelectionError):
        service.select(role="react_developer", level="junior", interview_type="panel", count=5)


def test_select_questions_rejects_invalid_count(service):
    with pytest.raises(QuestionSelectionError):
        service.select(role="react_developer", level="junior", interview_type="technical", count=7)


def test_available_roles_lists_all_roles(service):
    assert set(service.available_roles()) == VALID_ROLES