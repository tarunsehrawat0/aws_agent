import json

from app.intelligence.llm import client, OPENAI_MODEL


async def validate_agent_result(
    user_task: str,
    agent_result: str
) -> dict:

    instructions = """
    You are an AI agent result validator.

    Evaluate the agent's output based on the original task.

    Check:
    1. Is the result relevant?
    2. Does it answer the task?
    3. Is it sufficiently complete?
    4. Does it contain obvious errors or unsupported claims?

    Return valid JSON only:

    {
        "is_valid": true,
        "quality_score": 8,
        "reason": "The answer is relevant and complete."
    }
    """

    response = await client.responses.create(
        model=OPENAI_MODEL,
        instructions=instructions,
        input=f"""
        User task:
        {user_task}

        Agent result:
        {agent_result}
        """
    )

    try:
        result = json.loads(response.output_text)

        score = result.get("quality_score")

        if (
            not isinstance(score, (int, float))
            or isinstance(score, bool)
            or not 0 <= score <= 10
        ):
            raise ValueError("Invalid quality score.")

        if not isinstance(result.get("is_valid"), bool):
            raise ValueError("Invalid validation status.")

        if not isinstance(result.get("reason"), str):
            raise ValueError("Invalid validation reason.")

        return result

    except (json.JSONDecodeError, ValueError):
        return {
            "is_valid": False,
            "quality_score": 0,
            "reason": "The validation response was invalid."
        }