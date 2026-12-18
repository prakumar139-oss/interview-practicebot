---
mode: agent
description: Add a new interview feature following the repository skill workflow
---

Add a feature to the Interview Practice Bot following
`.github/skills/add-interview-feature/SKILL.md`:

1. Read `prd.md`, `specs/spec.md`, and `specs/tasks.md`; identify the task.
2. Write or extend tests first (backend: Pytest with mocked LLM; frontend:
   Vitest + React Testing Library).
3. Implement the feature within the existing layering (backend: routers →
   services → repositories; frontend: pages → hooks → services).
4. Run the relevant test suites and lint; fix failures before finishing.
5. Update `specs/tasks.md` checkboxes and any affected documentation.

Constraints: no scope creep, no secrets, no fake data, all AI calls mocked in
tests.