"""SQLite persistence for interview sessions and answers."""

from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

_SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
    id            TEXT PRIMARY KEY,
    role          TEXT NOT NULL,
    level         TEXT NOT NULL,
    interview_type TEXT NOT NULL,
    question_count INTEGER NOT NULL,
    status        TEXT NOT NULL DEFAULT 'in_progress',
    overall_score REAL,
    technical_avg REAL,
    behavioural_avg REAL,
    created_at    TEXT NOT NULL,
    completed_at  TEXT
);

CREATE TABLE IF NOT EXISTS answers (
    id            TEXT PRIMARY KEY,
    session_id    TEXT NOT NULL REFERENCES sessions(id),
    question_id   TEXT NOT NULL,
    question_text TEXT NOT NULL,
    category      TEXT NOT NULL,
    answer_text   TEXT NOT NULL,
    duration_seconds INTEGER NOT NULL,
    evaluation_json TEXT,
    created_at    TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_answers_session ON answers(session_id);
"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class SessionRepository:
    def __init__(self, db_path: str | Path):
        self._db_path = Path(db_path)

    def initialize(self) -> None:
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(_SCHEMA)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def create_session(
        self, role: str, level: str, interview_type: str, question_count: int
    ) -> dict[str, Any]:
        session_id = str(uuid.uuid4())
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO sessions (id, role, level, interview_type, question_count,"
                " status, created_at) VALUES (?, ?, ?, ?, ?, 'in_progress', ?)",
                (session_id, role, level, interview_type, question_count, _now()),
            )
        return self.get_session(session_id)

    def get_session(self, session_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sessions WHERE id = ?", (session_id,)
            ).fetchone()
        return dict(row) if row else None

    def list_sessions(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sessions ORDER BY created_at DESC"
            ).fetchall()
        return [dict(r) for r in rows]

    def save_answer(
        self,
        session_id: str,
        question_id: str,
        question_text: str,
        category: str,
        answer_text: str,
        duration_seconds: int,
        evaluation: dict[str, Any] | None,
    ) -> dict[str, Any]:
        answer_id = str(uuid.uuid4())
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO answers (id, session_id, question_id, question_text,"
                " category, answer_text, duration_seconds, evaluation_json, created_at)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    answer_id,
                    session_id,
                    question_id,
                    question_text,
                    category,
                    answer_text,
                    duration_seconds,
                    json.dumps(evaluation) if evaluation is not None else None,
                    _now(),
                ),
            )
        return self.get_answer(answer_id)

    def get_answer(self, answer_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM answers WHERE id = ?", (answer_id,)
            ).fetchone()
        return _decode_answer(row) if row else None

    def list_answers(self, session_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            # Order by insertion rowid: created_at has second-level granularity
            # and ties would make answer order (and thus question flow) unstable.
            rows = conn.execute(
                "SELECT * FROM answers WHERE session_id = ? ORDER BY rowid",
                (session_id,),
            ).fetchall()
        return [_decode_answer(r) for r in rows]

    def complete_session(self, session_id: str) -> dict[str, Any]:
        answers = self.list_answers(session_id)
        technical = [
            a["evaluation"]["overall_score"]
            for a in answers
            if a["evaluation"] and a["category"] == "technical"
        ]
        behavioural = [
            a["evaluation"]["overall_score"]
            for a in answers
            if a["evaluation"] and a["category"] == "behavioural"
        ]
        all_scores = technical + behavioural
        with self._connect() as conn:
            conn.execute(
                "UPDATE sessions SET status = 'completed', overall_score = ?,"
                " technical_avg = ?, behavioural_avg = ?, completed_at = ? WHERE id = ?",
                (
                    sum(all_scores) / len(all_scores) if all_scores else None,
                    sum(technical) / len(technical) if technical else None,
                    sum(behavioural) / len(behavioural) if behavioural else None,
                    _now(),
                    session_id,
                ),
            )
        return self.get_session(session_id)


def _decode_answer(row: sqlite3.Row) -> dict[str, Any]:
    answer = dict(row)
    raw = answer.pop("evaluation_json", None)
    answer["evaluation"] = json.loads(raw) if raw else None
    return answer