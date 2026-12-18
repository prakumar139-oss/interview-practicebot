#!/usr/bin/env python3
"""Export interview questions from GitHub Issues into the JSON question bank.

Repeatable export process (Phase 5):

1. Each GitHub Issue in the configured repository represents one interview
   question. Issue labels carry the metadata:
     - role:<value>       (e.g. role:react-developer)
     - level:<value>      (junior | intermediate | senior)
     - category:<value>   (technical | behavioural)
     - difficulty:<value> (easy | medium | hard)
2. The issue body contains the question text followed by an
   "Evaluation criteria:" section with one criterion per line (``- item``).
3. Run this script to fetch issues via the GitHub REST API and write
   ``backend/app/data/question_bank.json``.

Authentication (never committed):
    export GITHUB_TOKEN=...            # or GH_TOKEN
    # or pass --token-file path/to/file

Usage:
    python scripts/export_questions.py \
        --repo <owner>/<repo> \
        --out backend/app/data/question_bank.json

The script is deterministic: issues are sorted by number and ids are derived
from role/level/category/index, so re-running produces stable output.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

VALID_ROLES = {
    "react-developer": "react_developer",
    "frontend-developer": "frontend_developer",
    "javascript-developer": "javascript_developer",
    "typescript-developer": "typescript_developer",
    "full-stack-developer": "full_stack_developer",
    "nodejs-developer": "nodejs_developer",
}
VALID_LEVELS = {"junior", "intermediate", "senior"}
VALID_CATEGORIES = {"technical", "behavioural"}
VALID_DIFFICULTIES = {"easy", "medium", "hard"}


def fetch_issues(repo: str, token: str) -> list[dict]:
    """Fetch all open+closed issues (excluding PRs) from the repository.

    Uses curl for HTTP to avoid platform-specific SSL certificate issues
    with Python's urllib on some macOS installations.
    """
    import subprocess

    issues: list[dict] = []
    page = 1
    while True:
        url = (
            f"https://api.github.com/repos/{repo}/issues"
            f"?state=all&per_page=100&page={page}"
        )
        result = subprocess.run(
            [
                "curl", "-s", "-f",
                "-H", f"Authorization: Bearer {token}",
                "-H", "Accept: application/vnd.github+json",
                url,
            ],
            capture_output=True, text=True, timeout=60, check=True,
        )
        batch = json.loads(result.stdout)
        if not batch:
            break
        issues.extend(i for i in batch if "pull_request" not in i)
        if len(batch) < 100:
            break
        page += 1
    return issues


def parse_labels(labels: list[dict]) -> dict:
    parsed = {"role": None, "level": None, "category": None, "difficulty": None}
    for label in labels:
        name = label.get("name", "").lower()
        if name.startswith("role:"):
            parsed["role"] = VALID_ROLES.get(name.split(":", 1)[1])
        elif name.startswith("level:"):
            value = name.split(":", 1)[1]
            parsed["level"] = value if value in VALID_LEVELS else None
        elif name.startswith("category:"):
            value = name.split(":", 1)[1]
            parsed["category"] = value if value in VALID_CATEGORIES else None
        elif name.startswith("difficulty:"):
            value = name.split(":", 1)[1]
            parsed["difficulty"] = value if value in VALID_DIFFICULTIES else None
    return parsed


def parse_body(body: str) -> tuple[str, list[str]]:
    """Split issue body into question text and evaluation criteria."""
    body = body or ""
    criteria: list[str] = []
    match = re.search(r"(?im)^evaluation criteria\s*:", body)
    if match:
        question_text = body[: match.start()].strip()
        for line in body[match.end():].splitlines():
            line = line.strip()
            if line.startswith(("-", "*", "•")):
                criteria.append(line.lstrip("-*• ").strip())
            elif not line and criteria:
                break
    else:
        question_text = body.strip()
    return question_text, criteria


def build_question_bank(repo: str, issues: list[dict]) -> dict:
    counters: dict[tuple, int] = {}
    questions = []
    errors = []
    seen_texts: set[str] = set()
    for issue in sorted(issues, key=lambda i: i["number"]):
        if issue.get("state") != "open":
            continue  # closed issues (e.g. duplicates, tests) are excluded
        meta = parse_labels(issue.get("labels", []))
        missing = [k for k, v in meta.items() if not v]
        if missing:
            errors.append(f"issue #{issue['number']}: missing/invalid labels {missing}")
            continue
        text, criteria = parse_body(issue.get("body", ""))
        if not text or not criteria:
            errors.append(f"issue #{issue['number']}: missing question text or criteria")
            continue
        normalized = " ".join(text.lower().split())
        if normalized in seen_texts:
            errors.append(f"issue #{issue['number']}: duplicate question text, skipped")
            continue
        seen_texts.add(normalized)
        key = (meta["role"], meta["level"], meta["category"])
        counters[key] = counters.get(key, 0) + 1
        qid = (
            f"q-{meta['role'].replace('_developer', '')}-"
            f"{meta['level'][:3]}-{meta['category'][:3]}-"
            f"{counters[key]:03d}"
        )
        questions.append(
            {
                "id": qid,
                "role": meta["role"],
                "level": meta["level"],
                "category": meta["category"],
                "difficulty": meta["difficulty"],
                "question": text,
                "criteria": criteria,
            }
        )
    return {
        "version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source": {"repository": repo, "issue_count": len(issues)},
        "questions": questions,
        "export_errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, help="owner/repository")
    parser.add_argument("--out", default="backend/app/data/question_bank.json")
    parser.add_argument("--token-file", help="file containing the GitHub token")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token and args.token_file:
        token = Path(args.token_file).read_text().strip()
    if not token:
        print("ERROR: set GITHUB_TOKEN (or --token-file). Never commit tokens.", file=sys.stderr)
        return 1

    issues = fetch_issues(args.repo, token)
    bank = build_question_bank(args.repo, issues)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(bank, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(bank['questions'])} questions to {out_path}")
    for err in bank["export_errors"]:
        print(f"  skipped: {err}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())