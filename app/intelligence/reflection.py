
import json

from openai import AsyncOpenAI
from app.config import OPENAI_API_KEY, OPENAI_MODEL

client = AsyncOpenAI(api_key=OPENAI_API_KEY)


async def review_result(
    user_task: str,
    agent_result: str
) -> dict:

    instructions = """
    You are the reflection engine of a general-purpose AI agent.

    Review the agent's result against the user's original task.

    Return ONLY valid JSON using this structure:

    {
        "is_complete": true,
        "quality_score": 8,
        "issues": [],
        "improvements": [],
        "decision": "accept"
    }

    Rules:
    - quality_score must be between 1 and 10.
    - Identify missing, inaccurate, or unclear information.
    - Suggest practical improvements.
    - decision must be "accept" or "revise".
    - Use "revise" if important requirements are missing.
    - Do not claim to verify facts using sources you have not accessed.
    """

    try:
        response = await client.responses.create(
            model=OPENAI_MODEL,
            instructions=instructions,
            input=json.dumps({
                "user_task": user_task,
                "agent_result": agent_result
            })
        )

        result = json.loads(response.output_text)

        required_fields = [
            "is_complete",
            "quality_score",
            "issues",
            "improvements",
            "decision"
        ]

        for field in required_fields:
            if field not in result:
                raise ValueError(f"Missing field: {field}")

        if not isinstance(result["quality_score"], (int, float)):
            raise ValueError("Quality score must be numeric.")

        if not 1 <= result["quality_score"] <= 10:
            raise ValueError("Quality score must be between 1 and 10.")

        if result["decision"] not in ["accept", "revise"]:
            raise ValueError("Invalid reflection decision.")

        return result

    except Exception as error:
        print(f"Reflection error: {error}")
        raise RuntimeError(
            "Unable to review the agent result."
        ) from error
