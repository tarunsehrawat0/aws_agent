from app.orchestration.supervisor import select_specialists

from app.orchestration.specialist_agents import (
    run_specialist_agent
)

from app.orchestration.validation import (
    validate_agent_result
)


async def dynamic_collaboration(user_task: str) -> dict:

    selection = await select_specialists(user_task)

    selected_agents = selection["agents"]

    agent_results = {}
    previous_result = ""

    for agent_name in selected_agents:

        current_task = f"""
        Original user task:
        {user_task}

        Previous specialist findings:
        {previous_result if previous_result else "None"}

        Complete your part of the task as the {agent_name} specialist.
        """

        result = await run_specialist_agent(
            agent_name,
            current_task
        )

        validation = await validate_agent_result(
            user_task,
            result
        )

        agent_results[agent_name] = {
            "result": result,
            "validation": validation
        }

        previous_result = result

        if not validation["is_valid"]:
            break

    return {
        "status": "completed",
        "selected_agents": selected_agents,
        "selection_reason": selection["reason"],
        "agent_results": agent_results
    }


collaborate_agents = dynamic_collaboration