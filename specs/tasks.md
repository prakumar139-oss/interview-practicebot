# Tasks — Interview Practice Bot

Generated from [plan.md](./plan.md). Tests precede implementation (Constitution II).
`[P]` = Phase 7 implementation, `[H]` = Phase 8 hardening, `[D]` = Phase 9 delivery.

## T001 — Scaffold repository [P]

- [ ] T001 Create `.gitignore`, `.env.example`, root `README.md` stub.
- [ ] T002 Backend skeleton: `pyproject.toml`, `app/main.py` with `/api/health`,
      `app/config.py`; smoke test `tests/test_health.py`.
- [ ] T003 Frontend skeleton: Vite + React + TS + MUI + Router; smoke test for
      App render; Vitest configured.

## T002 — Question bank [P]

- [ ] T004 Write `backend/app/data/question_bank.json` (≥50 unique questions,
      all 6 roles, both categories, 3 levels).
- [ ] T005 Tests: uniqueness of ids/text, ≥50 count, role coverage, criteria
      presence (`tests/test_question_bank.py`).
- [ ] T006 Implement `services/question_service.py` (load, filter by
      role/level/type/count, fallback + actual count) until tests pass.

## T003 — Evaluation core [P]

- [ ] T007 Write schema tests for `BehaviouralEvaluation` /
      `TechnicalEvaluation` (valid, invalid, boundary scores).
- [ ] T008 Implement `schemas/evaluation.py` with STAR and technical schemas.
- [ ] T009 Write `LLMClient` tests with a mocked HTTP layer (success, malformed
      JSON → one retry → error, missing key, provider failure, rate limit).
- [ ] T010 Implement `app/llm.py` (OpenAI-compatible client, env config,
      timeouts, token limits) and `prompts/` (system prompt file + builders).
- [ ] T011 Write `EvaluationService` tests (behavioural vs technical dispatch,
      validation, retry-once, error propagation) with mocked LLMClient.
- [ ] T012 Implement `services/evaluation_service.py`.

## T004 — Sessions API [P]

- [ ] T013 Write repository tests (create session, save answer, list, stats)
      against a temp SQLite file.
- [ ] T014 Implement `repositories/session_repository.py`.
- [ ] T015 Write router tests: `POST /api/interviews`,
      `POST /api/interviews/{id}/answers`, `GET /api/interviews/{id}`,
      `GET /api/interviews/{id}/summary`, `GET /api/sessions` (mocked LLM).
- [ ] T016 Implement `routers/interviews.py`, `routers/sessions.py`, summary
      service (averages, strongest/weakest areas, recommended topics).

## T005 — Frontend [P]

- [ ] T017 Theme + layout components (AppShell, PageHeader) + tests.
- [ ] T018 API client (`services/api.ts`) + types mirroring backend schemas.
- [ ] T019 Dashboard page (roles, sessions, performance summary) + tests.
- [ ] T020 Configure page (role/level/type/count form, validation) + tests.
- [ ] T021 `useAnswerTimer` hook (elapsed, 2-min and 4-min nudges, no
      auto-submit) + tests with fake timers.
- [ ] T022 Interview workspace page (question, progress, answer, submit,
      evaluation display, error preservation) + tests.
- [ ] T023 Summary page (averages, question-wise scores, topics) + tests.
- [ ] T024 Session detail/history view + tests.

## T006 — Hardening [H]

- [ ] T025 Verify: no secrets in frontend bundle/logs; missing-key and
      provider-failure UX; rate-limit handling; token/request limits; system
      prompt in separate file; all AI mocked in tests.

## T007 — Delivery [D]

- [ ] T026 README (setup, run, test, demo), CI workflow (lint + tests),
      screenshots, demo script, hook/MCP/skill evidence, submission checklist,
      git tag v1.0.0.