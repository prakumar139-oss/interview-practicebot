# Feature Specification — Interview Practice Bot

**Feature branch:** `001-interview-practice-bot` · **Input:** [../prd.md](../prd.md) · **Status:** Approved

## 1. Overview

An AI-powered interview preparation platform. Candidates configure a mock
interview (role, experience level, type, question count), answer questions from
a curated JSON question bank against a timer, and receive per-question AI
evaluation (STAR for behavioural, criteria-based for technical) with scores,
feedback, and a model answer, followed by an end-of-interview summary.

## 2. User Scenarios & Testing

### User Story 1 — Configure and complete an interview (P1)

A candidate selects React Developer / Intermediate / Intermediate / Mixed / 5
questions, answers each question, and sees an evaluation after every
submission.

**Independent test:** completing a 5-question interview end-to-end with mocked
AI produces 5 evaluations and a summary.

### User Story 2 — Honest, structured evaluation (P1)

Each submitted answer is evaluated by the LLM and validated with Pydantic:
behavioural answers get STAR scores (situation/task/action/result) plus
clarity/relevance; technical answers get correctness/understanding/explanation/
examples/completeness/best-practices scores. Malformed model JSON is retried
once, then a clear error is surfaced and the candidate's answer is preserved.

### User Story 3 — Timer guidance (P2)

A per-question timer shows elapsed time and displays non-blocking suggestions
at ~2 minutes and ~4 minutes. It never auto-submits or clears the answer.

### User Story 4 — Summary and history (P2)

After the last question, a summary shows overall/technical/behavioural
averages, STAR averages, strongest areas, improvement areas, question-wise
scores, and recommended topics. Sessions persist in SQLite and appear on the
dashboard with a real performance summary.

### Edge cases

- Missing API key → clear configuration error, no crash.
- Provider failure / rate limit → error state with retry; answer preserved.
- Empty or very short answer → evaluated honestly (low score), not rejected.
- Question bank has fewer matching questions than requested → interview uses
  what exists and reports the actual count.

## 3. Functional Requirements

- **FR-001** Dashboard: welcome, start action, available roles, previous
  sessions, overall performance summary from persisted data.
- **FR-002** Configuration: 6 roles × 3 levels × 3 types × {5, 10, 15}
  questions; validated before starting.
- **FR-003** Question bank: ≥50 unique questions in `backend/app/data/` with
  role, level, category, difficulty, text, evaluation criteria; selection is
  deterministic-filtered from the bank (LLM never generates questions).
- **FR-004** Interview workspace: question, number, progress, remaining count,
  answer input, submit, timer; answer preserved during/after evaluation errors.
- **FR-005** Evaluation API: behavioural (STAR) and technical schemas;
  structured JSON validated by Pydantic; one retry on malformed output;
  evaluation rules (no inflation, no invented facts, specific feedback,
  model answers labelled as examples).
- **FR-006** Model answer view: original answer, score, breakdown, strengths,
  improvements, missing points, model answer, next action.
- **FR-007** Timer: elapsed display; non-blocking nudges at 2 and 4 minutes;
  `recommended_duration_seconds` in evaluation.
- **FR-008** Summary: overall/technical/behavioural averages, STAR averages,
  strongest/weakest areas, question-wise scores, recommended topics.
- **FR-009** Persistence: SQLite sessions, answers, evaluations; readable by
  dashboard and session detail views.

## 4. Key Entities

- **Question** — id, role, level, category, difficulty, text, criteria.
- **InterviewSession** — id, config (role/level/type/count), status, timestamps,
  aggregate scores.
- **AnswerRecord** — session id, question id, candidate answer, duration,
  evaluation (JSON), created at.
- **Evaluation** — overall_score, category, star_scores | technical_scores,
  strengths, improvements, missing_points, feedback, model_answer,
  recommended_duration_seconds.

See [data-model.md](./data-model.md).

## 5. Success Criteria (measurable)

- **SC-001:** A 5-question mixed interview completes end-to-end with mocked AI;
  all 5 evaluations render with correct schema-specific breakdowns.
- **SC-002:** 100% of LLM responses pass through Pydantic validation; malformed
  output triggers exactly one retry then a user-visible error.
- **SC-003:** Timer nudges appear at 120s and 240s without interrupting input.
- **SC-004:** ≥50 unique questions in the bank; zero duplicates (test-enforced).
- **SC-005:** Backend and frontend suites pass offline in CI; no secrets in the
  repository or frontend bundle.
- **SC-006:** Sessions persist across server restarts and appear on the
  dashboard.

## 6. Out of Scope

Per PRD §7: auth/multi-tenancy, voice/video, collaboration, billing, LLM
question generation, native mobile, hosting.