from app.orchestration.supervisor import select_specialist

from app.orchestration.specialist_agents import (
    run_specialist_agent
)


async def handoff_task(user_task: str) -> dict:

    # Step 1: Supervisor selects an agent
    selection = await select_specialist(user_task)

    agent_name = selection["agent"]

    # Step 2: Send task to selected specialist
    result = await run_specialist_agent(
        agent_name,
        user_task
    )

    # Step 3: Return specialist result
    return {
        "selected_agent": agent_name,
        "handoff_reason": selection["reason"],
        "result": result,
        "status": "completed"
    }