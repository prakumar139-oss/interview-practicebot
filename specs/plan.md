# Implementation Plan — Interview Practice Bot

**Branch:** `001-interview-practice-bot` · **Spec:** [spec.md](./spec.md) · **Constitution:** [.specify/memory/constitution.md](../.specify/memory/constitution.md)

## 1. Technical context

- **Backend:** Python 3.13, FastAPI, Pydantic v2, uvicorn, stdlib `sqlite3`,
  Pytest + httpx `TestClient`. Package managed with `pyproject.toml` (uv/pip).
- **Frontend:** Node 22, Vite + React 18 + TypeScript, Material UI v6, React
  Router v7, Axios, Vitest + React Testing Library + jsdom.
- **AI:** `LLMClient` in `backend/app/llm.py` calls a Qwen-compatible
  OpenAI-style `/chat/completions` endpoint. Config via env:
  `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL`, `LLM_TIMEOUT_SECONDS`,
  `LLM_MAX_TOKENS`. System prompt lives in `backend/app/prompts/`.
- **Testing posture:** all LLM calls mocked (dependency injection of
  `LLMClient`); suites run offline.

## 2. Architecture decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Question source | JSON bank filtered in Python | Deterministic, testable, no LLM hallucinated questions |
| Evaluation dispatch | Category-based strategy in `EvaluationService` | Clean separation of STAR vs technical prompts/schemas |
| LLM output contract | JSON mode + Pydantic validation + 1 retry | Constitution III |
| Persistence | stdlib `sqlite3` in a `Repository` class | No ORM dependency needed at this scale |
| State management | React hooks + custom hooks only | Avoid Redux/Zustand dependency (YAGNI) |
| Error surfacing | Typed API errors; frontend keeps answer text | FR-004 preservation requirement |

## 3. Project structure

Per PRD §6. Backend layering: `routers/` (HTTP) → `services/` (logic) →
`repositories/` (SQLite) + `llm.py` (AI). Frontend: `pages/` → `hooks/` →
`services/` (Axios) with shared `components/`, `types/`, `theme/`.

## 4. Implementation phases (mapped to tasks.md)

1. **Scaffold** — repo files (.gitignore, .env.example, README stub), backend
   and frontend skeletons that start and pass a smoke test.
2. **Question bank** — ≥50 questions JSON + loader/selection service + tests
   (uniqueness, coverage, filtering).
3. **Evaluation core** — prompts, LLMClient, schemas, EvaluationService with
   retry/validation; tests with mocked LLM.
4. **Sessions API** — SQLite repository, interview lifecycle endpoints,
   summary computation; tests.
5. **Frontend** — theme, API client, Dashboard, Configure, Interview
   workspace (timer hook), Evaluation/ModelAnswer views, Summary; component
   tests throughout.
6. **Hardening** — error states, rate-limit/missing-key handling, token
   limits, prompt file separation (Phase 8 checklist).
7. **Delivery** — README, CI workflow, evidence, screenshots, demo script,
   tag v1.0.0.

## 5. Complexity & risk notes

- **Risk:** LLM returns non-JSON or wrong schema → mitigated by JSON mode,
  Pydantic validation, single retry, typed error responses (tested).
- **Risk:** Question bank coverage gaps for some role/level combos → selection
  service falls back to broader role match and reports actual count (tested).
- No auth, no streaming, no background jobs — kept intentionally simple.

## 6. Validation

- Backend: `pytest` (offline, mocked LLM). Frontend: `vitest run`.
- CI: GitHub Actions runs both suites + lint on push/PR.
- Manual: 3-minute demo per PRD §9.