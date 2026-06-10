from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable


BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "career_guidance.db"


@contextmanager
def get_db_connection():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def create_database() -> None:
    with get_db_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT DEFAULT 'Student',
                qualification TEXT,
                interests TEXT,
                skills TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL DEFAULT 'default',
                student_id INTEGER,
                user_message TEXT NOT NULL,
                bot_response TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                FOREIGN KEY (student_id) REFERENCES students(id)
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS career_recommendations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                career_name TEXT NOT NULL,
                confidence_score REAL NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (student_id) REFERENCES students(id)
            )
            """
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_chat_session ON chat_history(session_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_recommendations_student ON career_recommendations(student_id)")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def csv_value(values: Iterable[str] | str | None) -> str:
    if values is None:
        return ""
    if isinstance(values, str):
        return values.strip()
    return ", ".join(value.strip() for value in values if value and value.strip())


def upsert_student(profile: dict) -> int:
    name = profile.get("name") or "Student"
    qualification = csv_value(profile.get("qualification"))
    interests = csv_value(profile.get("interests"))
    skills = csv_value(profile.get("skills"))
    now = utc_now()

    with get_db_connection() as conn:
        existing = conn.execute(
            """
            SELECT id FROM students
            WHERE name = ? AND qualification = ? AND interests = ? AND skills = ?
            ORDER BY id DESC LIMIT 1
            """,
            (name, qualification, interests, skills),
        ).fetchone()
        if existing:
            conn.execute("UPDATE students SET updated_at = ? WHERE id = ?", (now, existing["id"]))
            return int(existing["id"])

        cursor = conn.execute(
            """
            INSERT INTO students (name, qualification, interests, skills, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (name, qualification, interests, skills, now, now),
        )
        return int(cursor.lastrowid)


def save_chat(user_message: str, bot_response: str, session_id: str = "default", student_id: int | None = None) -> None:
    with get_db_connection() as conn:
        conn.execute(
            """
            INSERT INTO chat_history (session_id, student_id, user_message, bot_response, timestamp)
            VALUES (?, ?, ?, ?, ?)
            """,
            (session_id, student_id, user_message, bot_response, utc_now()),
        )


def save_recommendations(student_id: int, recommendations: list[dict]) -> None:
    with get_db_connection() as conn:
        for item in recommendations:
            conn.execute(
                """
                INSERT INTO career_recommendations (student_id, career_name, confidence_score, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (student_id, item["career_name"], float(item["confidence_score"]), utc_now()),
            )


def get_chat_history(limit: int = 50, session_id: str | None = None) -> list[dict]:
    limit = max(1, min(int(limit or 50), 200))
    query = """
        SELECT id, session_id, student_id, user_message, bot_response, timestamp
        FROM chat_history
    """
    params: list[object] = []
    if session_id:
        query += " WHERE session_id = ?"
        params.append(session_id)
    query += " ORDER BY id DESC LIMIT ?"
    params.append(limit)

    with get_db_connection() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]
