---
name: add-interview-feature
description: Use when adding or changing any Interview Practice Bot feature — guides reading the spec, writing tests first, implementing within the layering, validating, and updating documentation.
---

# Add Interview Feature

Repository-specific workflow for every feature change in this project.
Follow the steps in order; do not skip validation.

## 1. Read the specification

Before touching code, read:

1. `prd.md` — confirm the feature is in scope (PRD §3 functional
   requirements). If it is not, stop and update the PRD first.
2. `specs/spec.md` — find the relevant user story / FR / success criterion.
3. `specs/plan.md` and `specs/data-model.md` — respect the architecture
   decisions and entity definitions.
4. `specs/tasks.md` — locate the task; if none exists, add one.
5. `.specify/memory/constitution.md` — the non-negotiable principles.

## 2. Add or update tests first

Tests are written **before** implementation (Constitution II).

- **Backend** (`backend/tests/`): use Pytest with FastAPI `TestClient`.
  - Mock the LLM: inject a fake `LLMClient` (or monkeypatch
    `app.llm.LLMClient.complete`). Never call a real provider.
  - Cover the happy path **and** error paths (validation failure, provider
    error, missing key).
  - Run: `cd backend && python -m pytest -q` — confirm the new tests fail
    for the right reason.
- **Frontend** (`frontend/src/**/*.test.tsx`): use Vitest + React Testing
  Library.
  - Mock the API layer (`src/services/api.ts`) with `vi.mock`.
  - Cover rendering, interaction, loading/error states.
  - Run: `cd frontend && npm run test -- --run`.

Never weaken, skip, or delete an existing test to make the suite pass.

## 3. Implement the feature

- **Backend layering:** `routers/` (HTTP only) → `services/` (logic) →
  `repositories/` (SQLite). Schemas in `schemas/`, prompts in `prompts/`.
  All model access goes through `app/llm.py` (`LLMClient`).
- **Frontend:** pages in `src/pages/`, reusable UI in `src/components/`,
  data access in `src/services/api.ts`, hooks in `src/hooks/`, types in
  `src/types/` mirroring backend Pydantic schemas.
- Keep changes surgical; no unrelated refactors, no new dependencies without
  justification, no fake data or placeholder UI in production code.
- Secrets only via backend env vars; never log or expose them.

## 4. Run validation

```bash
cd backend && python -m pytest -q
cd frontend && npm run test -- --run
```

Both suites must pass. If the `tests-on-stop` hook is active it will re-run
them and block completion on failure — fix failures rather than bypassing.

## 5. Update documentation

- Tick the completed task checkboxes in `specs/tasks.md`.
- Update `README.md` if setup, usage, or behaviour changed.
- Update `prd.md` / `specs/` only when scope genuinely changed (and say why).
- If the change affects evaluation behaviour, re-check the honest-AI rules in
  `.github/prompts/review-evaluation.prompt.md`.

## Definition of done

- [ ] Feature traces to a PRD requirement and a task in `specs/tasks.md`.
- [ ] New tests written first; all backend + frontend tests pass offline.
- [ ] No secrets, no fake data, no scope creep.
- [ ] Documentation updated.