---
mode: ask
description: Review evaluation logic against the honest-AI rules
---

Review the evaluation code (`backend/app/services/evaluation_service.py`,
`backend/app/llm.py`, `backend/app/prompts/`, `backend/app/schemas/`) against
these rules from the PRD and constitution:

- No high scores given just to be encouraging.
- No invented experience, metrics, or achievements.
- Missing information is not treated as completed.
- Feedback is specific to the candidate's actual answer.
- Model answers are labelled as examples, not personal achievements.
- All model responses validated with Pydantic; malformed JSON retried once,
  then a clear error.
- API keys never exposed in frontend code or logs.

Report violations with file/line references and suggest minimal fixes.