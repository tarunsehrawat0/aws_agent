from app.knowledge.short_memory import (
    add_message,
    get_recent_messages,
    clear_session
)

from app.knowledge.long_memory import (
    initialize_memory_database,
    save_long_term_memory,
    get_long_term_memory,
    clear_long_term_memory
)

from app.knowledge.embeddings import create_embedding


def initialize_memory():
    initialize_memory_database()


def remember_message(session_id: str, role: str, content: str) -> dict:
    short_message = add_message(session_id, role, content)

    long_message = save_long_term_memory(
        session_id,
        role,
        content
    )

    return {
        "short_term": short_message,
        "long_term": long_message
    }


def get_conversation_memory(session_id: str) -> dict:
    return {
        "recent_messages": get_recent_messages(session_id),
        "saved_messages": get_long_term_memory(session_id)
    }


def clear_conversation_memory(session_id: str) -> dict:
    clear_session(session_id)

    deleted_count = clear_long_term_memory(session_id)

    return {
        "success": True,
        "deleted_messages": deleted_count
    }
def get_recent_memory_for_context(session_id: str, limit: int = 10) -> list:
    """
    Load recent conversation messages from SQLite.
    This also works after the application restarts.
    """
    messages = get_long_term_memory(session_id, limit=limit)

    return [
        {
            "role": message["role"],
            "content": message["content"]
        }
        for message in messages
    ]


async def remember_message_with_embedding(
    session_id: str,
    role: str,
    content: str
) -> dict:
    vector = await create_embedding(content)

    short_message = add_message(
        session_id,
        role,
        content
    )

    long_message = save_long_term_memory(
        session_id,
        role,
        content,
        embedding=vector
    )

    return {
        "short_term": short_message,
        "long_term": long_message,
        "embedding_created": True
    }