from collections import defaultdict

MAX_MESSAGES = 10

# Stores recent messages separately for each conversation.
_conversations = defaultdict(list)


def add_message(session_id: str, role: str, content: str) -> dict:
    if not session_id.strip():
        raise ValueError("Session ID cannot be empty.")

    if role not in ("user", "assistant"):
        raise ValueError("Role must be user or assistant.")

    if not content.strip():
        raise ValueError("Message cannot be empty.")

    message = {
        "role": role,
        "content": content
    }

    conversation = _conversations[session_id]
    conversation.append(message)

    # Keep only the latest 10 messages.
    _conversations[session_id] = conversation[-MAX_MESSAGES:]

    return message


def get_recent_messages(session_id: str) -> list:
    return _conversations.get(session_id, [])


def clear_session(session_id: str) -> None:
    _conversations.pop(session_id, None)