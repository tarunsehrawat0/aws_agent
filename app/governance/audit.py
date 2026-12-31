import sqlite3
import json

from pathlib import Path
from datetime import datetime, timezone


DATABASE_PATH = Path("data/agent_audit.db")


def get_audit_connection():

    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    return connection


def initialize_audit_database():

    with get_audit_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS audit_logs (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                event_type TEXT NOT NULL,

                session_id TEXT,

                details TEXT,

                created_at TEXT NOT NULL

            )
        """)


def log_event(
    event_type: str,
    details: dict,
    session_id: str = None
):

    if not event_type.strip():
        raise ValueError("Event type cannot be empty.")

    initialize_audit_database()

    created_at = datetime.now(
        timezone.utc
    ).isoformat()

    with get_audit_connection() as connection:

        cursor = connection.execute(
            """
            INSERT INTO audit_logs
            (event_type, session_id, details, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                event_type,
                session_id,
                json.dumps(details),
                created_at
            )
        )

        return cursor.lastrowid


def get_audit_logs(limit: int = 50):

    with get_audit_connection() as connection:

        rows = connection.execute(
            """
            SELECT *
            FROM audit_logs
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

        return [
            {
                "id": row["id"],
                "event_type": row["event_type"],
                "session_id": row["session_id"],
                "details": json.loads(row["details"]),
                "created_at": row["created_at"]
            }
            for row in rows
        ]