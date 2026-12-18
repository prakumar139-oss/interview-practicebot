# Interview Practice Bot

An AI-powered interview preparation platform. Candidates practise technical and
behavioural interviews for six job roles, answer questions against a timer, and
receive per-question AI evaluation — STAR-framework scoring for behavioural
answers, criteria-based scoring for technical answers — with scores, specific
feedback, and an ideal model answer, followed by an end-of-interview summary.

## Features

- **Dashboard** — welcome, available roles, previous sessions, and a real
  performance summary computed from persisted data.
- **Interview configuration** — 6 roles × 3 experience levels × 3 interview
  types (technical / behavioural / mixed) × 5, 10, or 15 questions.
- **Question bank** — 72 curated questions in
  `backend/app/data/question_bank.json`, exported from GitHub Issues via
  `scripts/export_questions.py`. The LLM never invents questions.
- **Interview workspace** — question, progress, per-question timer with
  non-blocking 2-minute and 4-minute suggestions, and answer preservation if
  evaluation fails.
- **AI evaluation** — structured JSON validated with Pydantic; behavioural
  answers get STAR scores (situation/task/action/result), technical answers get
  correctness/understanding/explanation/examples/completeness/best-practices
  scores. Malformed model output is retried once, then a clear error is shown.
- **Model answer** — every evaluation includes an example ideal answer,
  labelled as an example.
- **Summary** — overall/technical/behavioural averages, STAR averages,
  question-wise scores, strongest areas, improvement areas, and recommended
  topics to practise.
- **Persistence** — SQLite storage for sessions and evaluations.

## Technology stack

| Layer     | Technology |
|-----------|------------|
| Frontend  | React 18, TypeScript, Vite, Material UI, React Router, Axios, Vitest + React Testing Library |
| Backend   | Python 3.11+, FastAPI, Pydantic v2, uvicorn, SQLite, Pytest |
| AI        | Qwen-compatible OpenAI-style provider via a centralised `LLMClient` (works with OpenRouter, DashScope, or any `/chat/completions` endpoint) |

## Project structure

```
interview-practicebot/
├── prd.md                  # Product requirements
├── specs/                  # Spec Kit artifacts (constitution, spec, plan, data model, tasks)
├── .specify/               # Spec Kit memory and templates
├── .github/
│   ├── copilot-instructions.md
│   ├── prompts/            # Reusable Copilot prompt files
│   ├── skills/             # add-interview-feature + Spec Kit skills
│   ├── hooks/              # secret-guard, bouncer, tests-on-stop
│   └── workflows/          # CI
├── .vscode/                # settings.json, mcp.json (GitHub MCP)
├── scripts/
│   └── export_questions.py # GitHub Issues → question bank JSON
├── evidence/               # Hook/MCP proof, demo materials
├── backend/
│   ├── app/
│   │   ├── main.py         # FastAPI app factory
│   │   ├── config.py       # Env-driven settings
│   │   ├── llm.py          # LLMClient (only module that calls the provider)
│   │   ├── routers/        # HTTP layer
│   │   ├── services/       # Question selection, evaluation, summary
│   │   ├── repositories/   # SQLite persistence
│   │   ├── schemas/        # Pydantic request/response models
│   │   ├── prompts/        # System prompt file + builders
│   │   └── data/           # question_bank.json
│   └── tests/              # Pytest suite (offline, mocked LLM)
└── frontend/
    └── src/
        ├── pages/          # Dashboard, Configure, Interview, Summary
        ├── components/     # Reusable UI
        ├── hooks/          # useAnswerTimer
        ├── services/       # Axios API client
        ├── types/          # TS types mirroring backend schemas
        ├── utils/          # Helpers
        └── theme/          # MUI theme
```

## Setup

### Prerequisites

- Python 3.11+ (tested on 3.13)
- Node.js 20+ (tested on 22)
- An API key for a Qwen-compatible provider (e.g. OpenRouter or Alibaba
  DashScope)

### 1. Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

cp ../.env.example .env          # then edit .env
```

Edit `backend/.env`:

```ini
LLM_API_KEY=your-provider-key
LLM_BASE_URL=https://openrouter.ai/api/v1   # or your provider's base URL
LLM_MODEL=qwen/qwen3.5-397b-a17b            # any Qwen model on the provider
LLM_TIMEOUT_SECONDS=60
LLM_MAX_TOKENS=2048
DATABASE_PATH=data/interviews.db
```

> **Never commit `backend/.env`.** It is git-ignored; only `.env.example`
> (with empty values) is tracked.

Run the server:

```bash
.venv/bin/uvicorn app.main:app --port 8001
```

Health check: `curl http://localhost:8001/api/health` →
`{"status":"ok","llm_configured":true}`

### 2. Frontend

```bash
cd frontend
npm install
```

Point the frontend at the backend (default is `http://localhost:8001/api`):

```bash
# .env.development (git-ignored pattern; see frontend/.env.example)
VITE_API_BASE_URL=http://localhost:8001/api
```

Run the dev server:

```bash
npm run dev        # http://localhost:5173 (or next free port)
```

## Running tests

All tests run **offline** — every AI call is mocked.

```bash
# Backend (62 tests)
cd backend && .venv/bin/python -m pytest

# Frontend (25 tests)
cd frontend && npm run test -- --run
```

CI (`.github/workflows/ci.yml`) runs linting and both suites on every push.

## Regenerating the question bank

Questions live as GitHub Issues (one per question, labelled
`role:<x>`, `level:<x>`, `category:<x>`, `difficulty:<x>` with an
`Evaluation criteria:` list in the body). To re-export:

```bash
export GITHUB_TOKEN=<pat-with-repo-scope>
python scripts/export_questions.py \
  --repo <owner>/interview-practicebot \
  --out backend/app/data/question_bank.json
```

Closed issues and duplicate question texts are excluded automatically.

## API overview

| Method | Path | Purpose |
|--------|------|---------|
| GET  | `/api/health` | Status + whether the LLM key is configured |
| POST | `/api/interviews` | Create a session; returns the selected questions |
| GET  | `/api/interviews/{id}` | Session detail with answers |
| POST | `/api/interviews/{id}/answers` | Submit an answer; returns the evaluation |
| POST | `/api/interviews/{id}/complete` | Mark the session completed |
| GET  | `/api/interviews/{id}/summary` | End-of-interview summary |
| GET  | `/api/sessions` | Session history + dashboard stats |

## Evaluation rules (honest AI)

- Scores reflect answer quality only — no encouragement inflation.
- The model never invents experience, metrics, or achievements.
- Missing information is scored as missing, not treated as completed.
- Feedback is specific to the candidate's actual answer.
- Model answers are labelled as examples, never as personal achievements.
- All model output is Pydantic-validated; malformed JSON is retried once,
  then a clear error is returned and the candidate's answer is preserved.

## Documentation

- [prd.md](./prd.md) — problem, requirements, acceptance criteria, demo script
- [specs/](./specs/) — constitution, specification, plan, data model, tasks
- [evidence/](./evidence/) — guardrail hook proof, GitHub MCP proof
- [.github/skills/add-interview-feature/SKILL.md](./.github/skills/add-interview-feature/SKILL.md) — feature workflow