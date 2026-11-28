from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path
from typing import Any

from .models import Event, Goal


class MemoryStore:
    """Small persistent store. Private data stays outside the source repository."""

    def __init__(self, path: str | Path | None = None) -> None:
        if path is None:
            root = Path(os.environ.get("EGO_DATA_DIR", ".ego"))
            root.mkdir(parents=True, exist_ok=True)
            path = root / "ego.sqlite3"
        self.path = str(path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS events (
                    id TEXT PRIMARY KEY, kind TEXT NOT NULL, content TEXT NOT NULL,
                    source TEXT NOT NULL, metadata TEXT NOT NULL, created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, content TEXT NOT NULL,
                    source_event_id TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS goals (
                    id TEXT PRIMARY KEY, title TEXT NOT NULL, rationale TEXT NOT NULL,
                    status TEXT NOT NULL, created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS self_model (
                    key TEXT PRIMARY KEY, value TEXT NOT NULL,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
            """)

    def add_event(self, event: Event) -> None:
        with self._connect() as db:
            db.execute(
                "INSERT INTO events VALUES (?, ?, ?, ?, ?, ?)",
                (event.id, event.kind, event.content, event.source,
                 json.dumps(event.metadata, ensure_ascii=False), event.created_at),
            )

    def recent_events(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT * FROM events ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(row) for row in rows]

    def add_note(self, content: str, source_event_id: str | None = None) -> None:
        with self._connect() as db:
            db.execute(
                "INSERT INTO notes(content, source_event_id) VALUES (?, ?)",
                (content, source_event_id),
            )

    def list_notes(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT * FROM notes ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(row) for row in rows]

    def add_goal(self, goal: Goal) -> None:
        with self._connect() as db:
            db.execute(
                "INSERT INTO goals VALUES (?, ?, ?, ?, ?)",
                (goal.id, goal.title, goal.rationale, goal.status, goal.created_at),
            )

    def list_goals(self, status: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as db:
            if status:
                rows = db.execute(
                    "SELECT * FROM goals WHERE status=? ORDER BY created_at DESC", (status,)
                ).fetchall()
            else:
                rows = db.execute("SELECT * FROM goals ORDER BY created_at DESC").fetchall()
        return [dict(row) for row in rows]

    def set_self_field(self, key: str, value: Any) -> None:
        with self._connect() as db:
            db.execute(
                """INSERT INTO self_model(key, value) VALUES (?, ?)
                   ON CONFLICT(key) DO UPDATE SET value=excluded.value,
                   updated_at=CURRENT_TIMESTAMP""",
                (key, json.dumps(value, ensure_ascii=False)),
            )

    def get_self_model(self) -> dict[str, Any]:
        with self._connect() as db:
            rows = db.execute("SELECT key, value FROM self_model").fetchall()
        return {row["key"]: json.loads(row["value"]) for row in rows}
