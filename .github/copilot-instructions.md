# Interview Practice Bot — Copilot Instructions

## Project overview

AI-powered interview preparation platform. React + TypeScript + Vite + Material
UI frontend; Python FastAPI + Pydantic backend; Qwen-compatible LLM via a
centralised `LLMClient`. See `prd.md`, `specs/spec.md`, `specs/plan.md`, and
`.specify/memory/constitution.md`.

## Non-negotiable rules

1. **Scope:** implement only what `prd.md` and `specs/` define. No extra
   features.
2. **Tests first:** write/extend tests before implementation. Backend: Pytest.
   Frontend: Vitest + React Testing Library. Never weaken or skip tests.
3. **Offline tests:** all LLM calls must be mocked; no test may hit a real
   provider.
4. **Questions:** come only from `backend/app/data/question_bank.json`. The LLM
   evaluates answers; it never generates interview questions.
5. **Secrets:** API keys only via backend env vars (`LLM_API_KEY`, etc.).
   Never commit, log, or expose keys in frontend code.
6. **Validation:** every LLM response is parsed and validated with Pydantic;
   retry once on malformed JSON, then return a clear error.
7. **No fake data:** no hardcoded evaluation results, fake dashboard stats, or
   placeholder buttons in production code.

## Backend conventions

- Layering: `routers/` (HTTP only) → `services/` (logic) → `repositories/`
  (SQLite via stdlib `sqlite3`). Schemas in `schemas/`, prompts in `prompts/`.
- `LLMClient` (`app/llm.py`) is the only place that talks to the model
  provider; inject it into services for testability.
- Config via `app/config.py` reading environment variables; provide defaults
  that are safe (no keys).
- Run tests: `cd backend && python -m pytest`.

## Frontend conventions

- Pages in `src/pages/`, reusable UI in `src/components/`, data access in
  `src/services/api.ts` (Axios), shared types in `src/types/` mirroring backend
  Pydantic schemas, MUI theme in `src/theme/`.
- Custom hooks in `src/hooks/` (e.g. `useAnswerTimer`, `useEvaluation`).
- Every async surface needs loading, empty, and error states.
- Preserve the candidate's answer text during evaluation and on errors.
- Run tests: `cd frontend && npm test`.

## Validation commands

- Backend tests: `cd backend && python -m pytest -q`
- Frontend tests: `cd frontend && npm run test -- --run`
- Both must pass before considering any task complete.