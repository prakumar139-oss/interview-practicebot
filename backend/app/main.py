"""FastAPI application factory for the Interview Practice Bot."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings, get_settings


def create_app(
    settings: Settings | None = None,
    llm=None,
    repository_factory=None,
) -> FastAPI:
    settings = settings or get_settings()

    app = FastAPI(title="Interview Practice Bot", version="0.1.0")

    # Test seams: allow injecting a fake LLM and repository factory.
    if llm is not None:
        from app.routers import interviews as interviews_module

        app.dependency_overrides[interviews_module.get_evaluation_service] = (
            lambda: interviews_module.EvaluationService(llm=llm)
        )
    if repository_factory is not None:
        from app.routers import interviews as interviews_module

        app.dependency_overrides[interviews_module.get_repository] = repository_factory

    app.add_middleware(
        CORSMiddleware,
        # Vite may fall back to 5173/5174 when ports are taken.
        allow_origins=[
            "http://localhost:5173",
            "http://localhost:5174",
            "http://127.0.0.1:5173",
            "http://127.0.0.1:5174",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/health")
    def health() -> dict:
        return {"status": "ok", "llm_configured": settings.llm_configured}

    from app.routers.interviews import router as interviews_router
    from app.routers.sessions import router as sessions_router

    app.include_router(interviews_router, prefix="/api")
    app.include_router(sessions_router, prefix="/api")

    return app


app = create_app()