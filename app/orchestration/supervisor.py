import json

from app.intelligence.llm import client, OPENAI_MODEL


async def select_specialists(user_task: str) -> dict:

    instructions = """
    You are the supervisor of a multi-agent AI system.

    Select the specialists required for the user's task.

    Available agents:

    research:
    Research and information gathering.

    coding:
    Programming and software development.

    data_analysis:
    Dataset analysis and calculations.

    general:
    General questions and explanations.

    Rules:
    - Select only agents that are genuinely necessary.
    - Use one agent for simple tasks.
    - Use multiple agents when a task needs multiple skills.
    - Put agents in the order they should execute.
    - Always select at least one agent.

    Return valid JSON only:

    {
        "agents": ["research", "coding"],
        "reason": "The task needs research followed by programming."
    }
    """

    response = await client.responses.create(
        model=OPENAI_MODEL,
        instructions=instructions,
        input=user_task
    )

    allowed_agents = {
        "research",
        "coding",
        "data_analysis",
        "general"
    }

    try:
        result = json.loads(response.output_text)

        agents = result.get("agents")

        if (
            not isinstance(agents, list)
            or not agents
            or any(
                not isinstance(agent, str)
                or agent not in allowed_agents
                for agent in agents
            )
            or len(agents) != len(set(agents))
        ):
            raise ValueError("Invalid agent selection.")

        if not isinstance(result.get("reason"), str):
            raise ValueError("Invalid selection reason.")

        return result

    except (json.JSONDecodeError, ValueError):
        return {
            "agents": ["general"],
            "reason": "Default specialist selected."
        }
async def select_specialist(user_task: str) -> dict:

    result = await select_specialists(user_task)

    return {
        "agent": result["agents"][0],
        "reason": result["reason"]
    }