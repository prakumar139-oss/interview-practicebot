# PRD — Interview Practice Bot

## 1. Problem statement

Candidates preparing for technical and behavioural interviews lack a structured,
low-stakes way to practise answering questions and receive specific, honest,
actionable feedback. Self-practice without feedback reinforces weak answers, and
human mock interviews are expensive and hard to schedule.

## 2. Target user (primary)

**One primary user:** a frontend-leaning software engineer (Junior to Senior)
preparing for real job interviews in React / JavaScript / TypeScript / Node.js /
Full Stack roles.

**One problem:** they cannot tell whether their interview answers are strong,
what is missing, or how an ideal answer should sound.

**One happy path:**
Configure an interview (role, level, type, question count) → answer questions
against a timer → receive per-question AI evaluation (STAR for behavioural,
criteria-based for technical) with score, feedback, and a model answer → review
an end-of-interview summary with strengths, gaps, and recommended topics.

## 3. Functional requirements

### FR-1 Dashboard
- Welcome section, "Start New Interview" action.
- List of available interview roles.
- List of previous interview sessions (from SQLite persistence).
- Overall performance summary computed from stored sessions (no fake stats).

### FR-2 Interview configuration
- Job roles: React Developer, Frontend Developer, JavaScript Developer,
  TypeScript Developer, Full Stack Developer, Node.js Developer.
- Experience: Junior (0–2), Intermediate (3–5), Senior (6–10).
- Interview type: Technical, Behavioural, Mixed.
- Number of questions: 5, 10, or 15.

### FR-3 Question bank
- Structured JSON question bank in `backend/app/data/`, organised by job role,
  experience level, category (technical/behavioural), difficulty, question text,
  and expected evaluation criteria.
- At least 50 unique, high-quality questions covering the required topics
  (JS fundamentals/advanced, React hooks/rendering/performance/architecture,
  Redux/Zustand, TypeScript, HTML/CSS/a11y, REST/GraphQL, microfrontends,
  frontend performance, system design, leadership/teamwork/conflict,
  ownership/problem-solving).
- Questions are selected from the bank for the configured interview; the LLM
  never invents interview questions.

### FR-4 Interview workspace
- Shows current question, question number, progress, remaining count.
- Answer input area, Submit Answer button, per-question answer timer.
- On submit, calls the backend evaluation API.
- The candidate's answer is preserved during evaluation and on AI failure.

### FR-5 AI answer evaluation
- Behavioural: STAR evaluation (Situation, Task, Action, Result) plus
  communication clarity and relevance.
- Technical: correctness, conceptual understanding, explanation quality,
  practical examples, completeness, best practices.
- Structured JSON output validated with Pydantic; separate schemas for
  behavioural and technical results.
- Rules: no inflated scores, no invented metrics/experience, missing
  information is not treated as completed, feedback specific to the actual
  answer, model answers labelled as examples.
- Malformed JSON is retried once, then a clear error is returned.

### FR-6 Model answer display
- Candidate's original answer, overall score, evaluation breakdown, strengths,
  weaknesses/improvements, missing points, ideal model answer, and a
  "Next question" action.

### FR-7 Timer and duration guidance
- Per-question timer. Non-blocking suggestions at ~2 minutes and ~4 minutes.
- Timer never auto-submits or deletes an answer.
- Evaluation includes `recommended_duration_seconds`.

### FR-8 Interview summary
- Overall score, average technical score, average behavioural score,
  STAR averages where applicable, strongest areas, areas to improve,
  question-wise scores, recommended topics to practise next.

### FR-9 Persistence
- SQLite storage for interview sessions, answers, and evaluations.
- Sessions and summaries are readable from the dashboard.

## 4. Non-functional requirements

- **Security:** API keys only in backend environment variables; never in
  frontend code, logs, or the repository. `.env` is git-ignored.
- **Reliability:** graceful handling of missing API key, provider failure,
  rate limits, and malformed model output; token and request limits set.
- **Testability:** all AI calls mocked in tests; backend and frontend test
  suites run fully offline.
- **Usability:** responsive Material UI layout, loading/empty/error states,
  accessible forms and keyboard navigation.
- **Maintainability:** modular router/service/repository layering on the
  backend; reusable components and custom hooks on the frontend.

## 5. Technology stack

| Layer     | Technology |
|-----------|------------|
| Frontend  | React 18, TypeScript, Vite, Material UI, React Router, Axios, Vitest + React Testing Library |
| Backend   | Python 3.13, FastAPI, Pydantic v2, uvicorn, SQLite (stdlib `sqlite3`), Pytest |
| AI        | Qwen-compatible OpenAI-style provider via a centralised `LLMClient`; configurable model name and base URL; env-based API key |
| Data      | JSON question bank (`backend/app/data/`), SQLite for sessions/evaluations |
| CI        | GitHub Actions: lint + tests for backend and frontend |

## 6. Architecture

```
interview-practicebot/
├── prd.md                      ← this file
├── README.md
├── .env.example
├── .gitignore
├── frontend/                   # Vite + React + TS + MUI
│   └── src/
│       ├── components/         # reusable UI (QuestionCard, ScoreBreakdown, Timer, …)
│       ├── pages/              # Dashboard, Configure, Interview, Summary, SessionDetail
│       ├── hooks/              # useInterview, useAnswerTimer, useEvaluation
│       ├── services/           # Axios API client
│       ├── types/              # shared TS types mirroring backend schemas
│       ├── utils/              # formatting, score helpers
│       └── theme/              # MUI theme
├── backend/
│   ├── app/
│   │   ├── routers/            # /api/interviews, /api/evaluate, /api/sessions
│   │   ├── services/           # question selection, evaluation orchestration, summary
│   │   ├── schemas/            # Pydantic request/response models
│   │   ├── repositories/       # SQLite access
│   │   ├── prompts/            # system prompt file + prompt builders
│   │   ├── data/               # question_bank.json
│   │   ├── config.py           # env-driven settings
│   │   ├── llm.py              # LLMClient (Qwen-compatible provider)
│   │   └── main.py             # FastAPI app
│   ├── tests/
│   └── pyproject.toml
├── .github/                    # copilot-instructions, prompts, skills, hooks, workflows
├── .vscode/                    # settings.json, mcp.json
├── specs/                      # Spec Kit artifacts (constitution, spec, plan, tasks)
└── evidence/                   # hook/MCP/skill proof, screenshots, demo script
```

**Request flow:** Frontend (React) → Axios → FastAPI router → service layer →
`LLMClient` (Qwen-compatible endpoint) → Pydantic-validated JSON → persisted to
SQLite → returned to frontend for display.

## 7. Out of scope

- User accounts, authentication, and multi-tenant data.
- Voice/video interview recording and speech-to-text.
- Real-time collaboration, scheduling, or recruiter features.
- Payment/billing, analytics dashboards beyond the summary.
- Question generation by the LLM (questions come only from the JSON bank).
- Mobile native apps; deployment/hosting beyond local run instructions.

## 8. Acceptance criteria

1. A user can configure an interview and complete it end-to-end with questions
   drawn from the JSON bank for the chosen role/level/type/count.
2. Every submitted answer receives a Pydantic-validated evaluation with a score,
   category-appropriate breakdown, strengths, improvements, and a model answer.
3. Behavioural answers are evaluated with STAR scores; technical answers with
   the technical criteria schema.
4. The timer shows elapsed time and non-blocking 2-minute/4-minute suggestions;
   it never auto-submits.
5. If the AI provider fails or returns malformed JSON (after one retry), the
   user sees a clear error and their answer text is preserved.
6. The interview summary shows overall/technical/behavioural averages,
   question-wise scores, and recommended topics.
7. Sessions persist in SQLite and appear on the dashboard with a real
   performance summary.
8. All backend and frontend tests pass offline with mocked AI calls; CI runs
   lint + tests.
9. No API keys or secrets appear in the repository or frontend bundle.

## 9. Three-minute demo walkthrough

1. **(0:00–0:30)** Open the dashboard: welcome, available roles, previous
   sessions, overall performance summary. Click **Start New Interview**.
2. **(0:30–1:00)** Configure: React Developer, Intermediate, Mixed, 5 questions.
   Start the interview.
3. **(1:00–2:00)** Answer a behavioural question; the timer runs and shows the
   2-minute nudge. Submit; watch the STAR breakdown, score, feedback, and model
   answer render.
4. **(2:00–2:30)** Answer a technical question; submit; show the technical
   criteria breakdown and improvements.
5. **(2:30–3:00)** Finish the interview; show the summary (averages,
   question-wise scores, recommended topics) and the updated dashboard with the
   new session persisted.