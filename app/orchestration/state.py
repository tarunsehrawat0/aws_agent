from typing import TypedDict, Any, Optional


class AgentState(TypedDict, total=False):

    # Original user request
    user_task: str

    # Planning information
    plan: dict

    # Reasoning information
    reasoning: dict

    # Execution information
    execution_results: list

    # Final answer
    final_answer: str

    # Workflow status
    status: str

    # Error information
    error: Optional[str]

    # Conversation identifier
    session_id: str

    # Conversation history
    messages: list
    # Reflection information
    reflection: str

    #agent state can hold any additional information as needed
    attempt_count: int
    max_attempts: int

    #multiagent state
    selected_agent: str
    agent_results: dict
    handoff_reason: str

