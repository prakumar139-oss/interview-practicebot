"""Session history and dashboard statistics endpoints."""

from fastapi import APIRouter, Depends

from app.repositories.session_repository import SessionRepository
from app.schemas.interview import DashboardStats, SessionOut, SessionsListOut
from app.routers.interviews import get_repository

router = APIRouter(tags=["sessions"])


@router.get("/sessions", response_model=SessionsListOut)
def list_sessions(repository: SessionRepository = Depends(get_repository)) -> SessionsListOut:
    sessions = [SessionOut(**s) for s in repository.list_sessions()]
    completed = [s for s in sessions if s.status == "completed" and s.overall_score is not None]
    scores = [s.overall_score for s in completed]
    stats = DashboardStats(
        total_sessions=len(sessions),
        completed_sessions=len(completed),
        average_overall_score=round(sum(scores) / len(scores), 1) if scores else None,
        best_score=max(scores) if scores else None,
    )
    return SessionsListOut(sessions=sessions, stats=stats)