# Interview Practice Bot Constitution

## Core Principles

### I. Spec-First Development
Every feature traces to `prd.md` and the feature specification in `specs/`.
No feature is implemented outside the approved PRD scope. Scope changes require
a PRD update first.

### II. Test-First (NON-NEGOTIABLE)
Tests are written before implementation. Backend uses Pytest; frontend uses
Vitest + React Testing Library. All AI provider calls are mocked — the test
suite must pass fully offline. Tests are never weakened, skipped, or deleted to
make them pass.

### III. Honest AI Evaluation
The LLM evaluates; it never invents. Questions come only from the JSON question
bank. Evaluations are Pydantic-validated structured JSON with one retry on
malformed output, then a clear error. Scores must reflect answer quality — no
encouragement inflation, no invented metrics, and model answers are labelled as
examples.

### IV. Security by Default
API keys live only in backend environment variables (`.env`, git-ignored).
Secrets are never committed, logged, or exposed to the frontend. Guardrails
(secret guard, dangerous-command bouncer, tests-on-stop) are configured and
verified with evidence.

### V. Modular Architecture & Simplicity
Backend follows routers → services → repositories layering with a single
centralised `LLMClient`. Frontend uses reusable components and custom hooks.
No unnecessary dependencies, no fake data in production code, no placeholder
UI. YAGNI applies.

## Quality Gates

- CI runs linting and the full backend + frontend test suite on every push.
- Every feature ships with tests covering its happy path and error paths.
- Loading, empty, and error states are required for every async UI surface.
- Evidence for hooks, MCP usage, and skills is stored in `evidence/` — claims
  without verification are prohibited.

## Governance

This constitution supersedes ad-hoc practices. Amendments require a documented
rationale and a PRD/spec update. All implementation tasks in `specs/` must
comply with these principles; complexity beyond them must be justified in the
plan.

**Version:** 1.0.0 | **Ratified:** 2026-12-18