"""Interview lifecycle endpoints: create, answer, complete, summary."""

from fastapi import APIRouter, Depends, HTTPException

from app.llm import LLMError
from app.repositories.session_repository import SessionRepository
from app.schemas.evaluation import BehaviouralEvaluation, TechnicalEvaluation
from app.schemas.interview import (
    AnswerOut,
    AnswerSubmission,
    EvaluationResponse,
    InterviewConfig,
    SessionCreated,
    SessionDetail,
    SessionOut,
    SummaryOut,
)
from app.services.evaluation_service import EvaluationService
from app.services.question_service import QuestionSelectionError, QuestionService
from app.services.summary_service import build_summary

router = APIRouter(tags=["interviews"])


def get_question_service() -> QuestionService:
    return QuestionService()


def get_evaluation_service() -> EvaluationService:
    return EvaluationService()


def get_repository() -> SessionRepository:
    from app.config import get_settings

    repository = SessionRepository(get_settings().database_file)
    repository.initialize()
    return repository


@router.post("/interviews", response_model=SessionCreated)
def create_interview(
    config: InterviewConfig,
    question_service: QuestionService = Depends(get_question_service),
    repository: SessionRepository = Depends(get_repository),
) -> SessionCreated:
    try:
        questions = question_service.select(
            role=config.role,
            level=config.level,
            interview_type=config.interview_type,
            count=config.question_count,
        )
    except QuestionSelectionError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    session = repository.create_session(
        role=config.role,
        level=config.level,
        interview_type=config.interview_type,
        question_count=config.question_count,
    )
    return SessionCreated(session_id=session["id"], questions=questions)


@router.get("/interviews/{session_id}", response_model=SessionDetail)
def get_interview(
    session_id: str, repository: SessionRepository = Depends(get_repository)
) -> SessionDetail:
    session = repository.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    answers = [_to_answer_out(a) for a in repository.list_answers(session_id)]
    return SessionDetail(session=SessionOut(**session), answers=answers)


@router.post("/interviews/{session_id}/answers", response_model=EvaluationResponse)
def submit_answer(
    session_id: str,
    submission: AnswerSubmission,
    evaluation_service: EvaluationService = Depends(get_evaluation_service),
    repository: SessionRepository = Depends(get_repository),
) -> EvaluationResponse:
    session = repository.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # The question must belong to this session's configuration; we re-select
    # from the bank to resolve the question metadata deterministically.
    question = _resolve_question(session, submission.question_id)
    if question is None:
        raise HTTPException(status_code=404, detail="Question not found in this interview")

    try:
        evaluation = evaluation_service.evaluate(
            question=question, category=question["category"], answer=submission.answer_text
        )
    except LLMError as exc:
        # Answer is NOT persisted with a bogus evaluation; the client keeps it.
        raise HTTPException(status_code=502, detail=f"Evaluation failed: {exc}") from exc

    answer = repository.save_answer(
        session_id=session_id,
        question_id=question["id"],
        question_text=question["question"],
        category=question["category"],
        answer_text=submission.answer_text,
        duration_seconds=submission.duration_seconds,
        evaluation=evaluation.model_dump(),
    )
    return EvaluationResponse(answer=_to_answer_out(answer))


@router.post("/interviews/{session_id}/complete", response_model=SessionOut)
def complete_interview(
    session_id: str, repository: SessionRepository = Depends(get_repository)
) -> SessionOut:
    session = repository.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return SessionOut(**repository.complete_session(session_id))


@router.get("/interviews/{session_id}/summary", response_model=SummaryOut)
def get_summary(
    session_id: str, repository: SessionRepository = Depends(get_repository)
) -> SummaryOut:
    session = repository.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    answers = repository.list_answers(session_id)
    return SummaryOut(**build_summary(session, answers))


def _resolve_question(session: dict, question_id: str) -> dict | None:
    """Find the question metadata for an id within the session's config."""
    service = QuestionService()
    for candidate in service.all_questions():
        if candidate["id"] == question_id:
            if (
                candidate["role"] == session["role"]
                and candidate["level"] == session["level"]
            ):
                return candidate
            return None
    return None


def _to_answer_out(answer: dict) -> AnswerOut:
    return AnswerOut(
        id=answer["id"],
        session_id=answer["session_id"],
        question_id=answer["question_id"],
        question_text=answer["question_text"],
        category=answer["category"],
        answer_text=answer["answer_text"],
        duration_seconds=answer["duration_seconds"],
        evaluation=answer["evaluation"],
        created_at=answer["created_at"],
    )