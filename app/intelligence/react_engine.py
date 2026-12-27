
from app.intelligence.planner import create_plan
from app.intelligence.reasoning import evaluate_plan
from app.intelligence.reflection import review_result


async def run_agent(user_task: str) -> dict:
    """
    Basic ReAct-style agent workflow.

    This version plans and evaluates a task.
    Tool execution will be connected in the next phase.
    """

    try:
        # 1. Understand and plan the task
        plan = await create_plan(user_task)

        # 2. Evaluate the plan
        reasoning = await evaluate_plan(
            user_task,
            plan
        )

        # 3. Check whether approval is required
        if reasoning["needs_human_approval"]:
            return {
                "status": "approval_required",
                "plan": plan,
                "reasoning": reasoning
            }

        # 4. Return the plan for execution
        return {
            "status": "ready_for_execution",
            "plan": plan,
            "reasoning": reasoning,
            "next_action": reasoning["next_action"]
        }

    except Exception as error:
        print(f"Agent error: {error}")
        raise RuntimeError(
            "The agent workflow failed."
        ) from error
