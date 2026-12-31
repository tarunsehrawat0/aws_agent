from app.intelligence.llm import generate_response
from app.governance.skills import get_skill


async def run_specialist_agent(
    agent_name: str,
    user_task: str
) -> str:

    if not user_task or not user_task.strip():
        raise ValueError("User task cannot be empty.")

    skill = get_skill(agent_name)

    instructions = skill["instructions"]

    prompt = f"""
{instructions}

User Task:
{user_task}

Complete the task according to your specialist role.
"""

    result = await generate_response(prompt)

    return result
