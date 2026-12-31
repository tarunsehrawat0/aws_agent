import sqlite3
from pathlib import Path
from datetime import datetime, timezone
import json

DATABASE_PATH = Path("data/agent_memory.db")


def get_connection():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_memory_database():
    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversation_memory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL,
                embedding TEXT
            )
        """)

        # Upgrade an existing database without deleting old messages.
        columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(conversation_memory)"
            ).fetchall()
        }

        if "embedding" not in columns:
            connection.execute("""
                ALTER TABLE conversation_memory
                ADD COLUMN embedding TEXT
            """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_memory_session
            ON conversation_memory(session_id, id)
        """)


def save_long_term_memory(
    session_id: str,
    role: str,
    content: str,
    embedding: list = None
) -> dict:

    if not session_id.strip():
        raise ValueError("Session ID cannot be empty.")

    if role not in ("user", "assistant"):
        raise ValueError("Role must be user or assistant.")

    if not content.strip():
        raise ValueError("Message cannot be empty.")

    created_at = datetime.now(timezone.utc).isoformat()

    embedding_json = (
        json.dumps(embedding)
        if embedding is not None
        else None
    )

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO conversation_memory
            (session_id, role, content, created_at, embedding)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                session_id,
                role,
                content,
                created_at,
                embedding_json
            )
        )

        memory_id = cursor.lastrowid

    return {
        "id": memory_id,
        "session_id": session_id,
        "role": role,
        "content": content,
        "created_at": created_at
    }


def get_long_term_memory(session_id: str, limit: int = 50) -> list:

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, session_id, role, content, created_at
            FROM conversation_memory
            WHERE session_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (session_id, limit)
        ).fetchall()

    return [dict(row) for row in reversed(rows)]


def get_all_embedded_memories(session_id: str) -> list:

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, session_id, role, content, created_at, embedding
            FROM conversation_memory
            WHERE session_id = ?
            AND embedding IS NOT NULL
            """,
            (session_id,)
        ).fetchall()

    memories = []

    for row in rows:
        memory = dict(row)
        memory["embedding"] = json.loads(memory["embedding"])
        memories.append(memory)

    return memories


def clear_long_term_memory(session_id: str) -> int:

    with get_connection() as connection:
        cursor = connection.execute(
            """
            DELETE FROM conversation_memory
            WHERE session_id = ?
            """,
            (session_id,)
        )

        return cursor.rowcount