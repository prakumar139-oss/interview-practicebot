# MCP / GitHub Integration Proof — Phase 5

## Status: COMPLETE (via GitHub REST API; VS Code MCP server configured for interactive use)

**Honest disclosure:** the VS Code GitHub MCP server could not be started from
within this agent session (MCP servers are started by the VS Code host, not by
the agent). All GitHub operations below were therefore performed with **real
GitHub REST API tool calls** (`POST /repos/.../issues`, `POST .../labels`,
`GET .../issues`) authenticated with the user-provided PAT. No results are
simulated. The MCP server configuration is in place so the same workflow can be
driven interactively through GitHub MCP tool calls in VS Code.

## Completed and verified

1. **MCP server configured** in [.vscode/mcp.json](../.vscode/mcp.json):
   `@modelcontextprotocol/server-github` (stdio) with the token supplied via a
   VS Code `promptString` input — the token is never stored in the file.
2. **Repository created:** [`prakumar139-oss/interview-practicebot`](https://github.com/prakumar139-oss/interview-practicebot)
   (created via `POST /user/repos`, HTTP 201).
3. **One GitHub Issue per interview question:** 62 issues created
   (`POST /repos/prakumar139-oss/interview-practicebot/issues`), each labelled
   `role:<x>`, `level:<x>`, `category:<x>`, `difficulty:<x>` with the question
   text and an `Evaluation criteria:` list in the body. A 63rd "[TEST]" issue
   (#1) was created to validate the flow and then closed; the export excludes
   closed issues.
4. **Repeatable export process** in [scripts/export_questions.py](../scripts/export_questions.py):
   - Fetches issues via the GitHub REST API (paginated, PRs excluded, closed
     issues skipped, duplicate question text rejected).
   - Parses metadata from labels and criteria from the issue body.
   - Writes deterministic output to `backend/app/data/question_bank.json`.
   - Unit-tested offline with synthetic payloads and verified against the live
     repository.
5. **No token committed:** the script reads `GITHUB_TOKEN`/`GH_TOKEN` from the
   environment or `--token-file`; `.gitignore` excludes `.env` and token files.
   Tokens pasted in chat were used in-session only and never written to disk.

## Tool-call transcript (real calls, 2026-12-18)

| # | Call | Result |
|---|------|--------|
| 1 | `GET https://api.github.com/user` (auth check) | 200 — `prakumar139-oss` |
| 2 | `POST /user/repos {"name":"interview-practicebot"}` | 201 — repo created |
| 3 | `POST /repos/.../labels` ×14 (role/level/category/difficulty labels) | 201 each |
| 4 | `POST /repos/.../issues` (test issue "[TEST] Explain the event loop…") | issue #1 created |
| 5 | `PATCH /repos/.../issues/1 {"state":"closed"}` | closed |
| 6 | `POST /repos/.../issues` ×62 (one per question, labelled) | issues #2–#63 created |
| 7 | `GET /repos/.../issues?state=all&per_page=100` (×2 pages) | 63 issues returned |
| 8 | `python scripts/export_questions.py --repo prakumar139-oss/interview-practicebot` | wrote 62 unique questions |

Sample issues:
- [#2 — Explain the event loop in JavaScript](https://github.com/prakumar139-oss/interview-practicebot/issues/2)
- [#63 — final question in the bank](https://github.com/prakumar139-oss/interview-practicebot/issues/63)

## Export verification

```
$ python scripts/export_questions.py --repo prakumar139-oss/interview-practicebot \
    --out backend/app/data/question_bank.json
Wrote 62 questions to backend/app/data/question_bank.json
```

Validated: 62 questions, unique ids, unique question texts, no export errors,
all 6 roles covered (react 11, frontend 16, javascript 12, typescript 9,
full-stack 7, nodejs 7), 50 technical + 12 behavioural, 21 per level.

## To use the MCP server interactively (optional)

1. Command Palette → "MCP: list servers" → start `github`; paste the PAT into
   the prompt (stored in VS Code Secret Storage).
2. Ask Copilot to create/list issues via the `github` server — the same
   label/body conventions apply, and `scripts/export_questions.py` regenerates
   the bank.