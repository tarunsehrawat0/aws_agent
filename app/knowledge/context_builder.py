from app.knowledge.memory_manager import get_recent_memory_for_context


MAX_CONTEXT_MESSAGES = 10


def build_conversation_context(
    session_id: str,
    current_message: str
) -> list:
    """
    Build the message history that will be sent to the AI model.
    """

    history = get_recent_memory_for_context(
        session_id,
        limit=MAX_CONTEXT_MESSAGES
    )

    context = [
        {
            "role": "system",
            "content": (
                "You are a helpful general-purpose AI agent. "
                "Use the conversation history when answering follow-up "
                "questions. Do not invent personal details. "
                "If information is missing, ask the user."
            )
        }
    ]

    context.extend(history)

    # Add the current message after previous conversation messages.
    context.append({
        "role": "user",
        "content": current_message
    })

    return context