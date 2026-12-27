
import json

from openai import AsyncOpenAI
from app.config import OPENAI_API_KEY, OPENAI_MODEL

client = AsyncOpenAI(api_key=OPENAI_API_KEY)


async def evaluate_plan(
    user_task: str,
    plan: dict
) -> dict:

    instructions = """
    You are the reasoning engine of a general-purpose AI agent.

    Evaluate the user's task and the proposed execution plan.

    Return ONLY valid JSON using this structure:

    {
        "plan_is_suitable": true,
        "reason": "Explanation of your evaluation",
        "next_action": "The next action to perform",
        "needs_human_approval": false
    }

    Rules:
    - Check whether the plan addresses the user's goal.
    - Identify missing or unclear steps.
    - Recommend one specific next action.
    - Require human approval for sensitive or consequential actions.
    - Do not claim that an action has been executed.
    """

    try:
        response = await client.responses.create(
            model=OPENAI_MODEL,
            instructions=instructions,
            input=json.dumps({
                "user_task": user_task,
                "plan": plan
            })
        )

        result = json.loads(response.output_text)

        required_fields = [
            "plan_is_suitable",
            "reason",
            "next_action",
            "needs_human_approval"
        ]

        for field in required_fields:
            if field not in result:
                raise ValueError(f"Missing field: {field}")

        return result

    except Exception as error:
        print(f"Reasoning error: {error}")
        raise RuntimeError(
            "Unable to evaluate the task plan."
        ) from error
