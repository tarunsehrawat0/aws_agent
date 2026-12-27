
import json

from openai import AsyncOpenAI
from app.config import OPENAI_API_KEY, OPENAI_MODEL

client = AsyncOpenAI(api_key=OPENAI_API_KEY)


async def create_plan(user_task: str) -> dict:
    instructions = """
    You are the task planning module of a general-purpose AI agent.

    Understand the user's task and create a practical execution plan.

    Return ONLY valid JSON with this structure:
    {
        "task_type": "research, document, coding, data_analysis, or general",
        "goal": "The main goal of the task",
        "steps": [
            "First step",
            "Second step",
            "Third step"
        ],
        "requires_tools": true,
        "risk_level": "low, medium, or high"
    }

    Rules:
    - Create clear, actionable steps.
    - Use 2 to 7 steps.
    - Set requires_tools to true if external tools or files are needed.
    - Never claim that a tool has already been used.
    - Do not execute the task. Only create the plan.
    """

    try:
        response = await client.responses.create(
            model=OPENAI_MODEL,
            instructions=instructions,
            input=user_task
        )

        result = json.loads(response.output_text)

        required_fields = [
            "task_type",
            "goal",
            "steps",
            "requires_tools",
            "risk_level"
        ]

        for field in required_fields:
            if field not in result:
                raise ValueError(f"Missing field: {field}")

        if not isinstance(result["steps"], list):
            raise ValueError("Steps must be a list.")

        return result

    except Exception as error:
        print(f"Planner error: {error}")
        raise RuntimeError("Unable to create a task plan.") from error
