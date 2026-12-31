from langgraph.graph import StateGraph, START, END
from langgraph.errors import GraphRecursionError

from app.orchestration.state import AgentState

from app.intelligence.planner import create_plan
from app.intelligence.reasoning import evaluate_plan
from app.intelligence.llm import generate_response
from app.execution.agent_loop import run_agent_loop


async def planner_node(state: AgentState):
    task = state.get("user_task", "")
    plan = await create_plan(task)
    return {
        "plan": plan,
        "status": "planned"
    }


async def reasoning_node(state: AgentState):
    task = state.get("user_task", "")
    plan = state.get("plan", {})
    reasoning = await evaluate_plan(task, plan)
    return {
        "reasoning": reasoning,
        "status": "evaluated"
    }


def route_after_reasoning(state: AgentState) -> str:
    reasoning = state.get("reasoning", {})

    if reasoning.get("needs_human_approval", False):
        return "approval_required"

    if not reasoning.get("plan_is_suitable", False):
        return "rejected"

    return "assistant"


async def tool_execution_node(state: AgentState):
    task = state.get("user_task", "")

    try:
        result = await run_agent_loop(task)

        return {
            "execution_results": [result],
            "final_answer": str(result),
            "status": "executed",
            "error": None
        }

    except Exception as error:
        return {
            "execution_results": [],
            "final_answer": "",
            "status": "execution_failed",
            "error": str(error)
        }


async def reflection_node(state: AgentState):
    task = state.get("user_task", "")
    result = state.get("final_answer", "")

    reflection_prompt = f"""
    You are the reflection module of an AI agent.

    Original user task:
    {task}

    Agent execution result:
    {result}

    Review the result.

    Check:
    1. Does it answer the user's task?
    2. Is it relevant and clear?
    3. Is any important information missing?
    4. Are there limitations or errors?

    Return a concise review with:
    - quality: good or needs_improvement
    - explanation: short reason
    - final_answer: improved answer, if needed
    """

    try:
        review = await generate_response(reflection_prompt)

        return {
            "reflection": review,
            "final_answer": review,
            "status": "completed",
            "error": None
        }

    except Exception as error:
        return {
            "reflection": "Reflection could not be completed.",
            "status": "reflection_failed",
            "error": str(error)
        }


def route_after_execution(state: AgentState) -> str:
    if state.get("status") != "execution_failed":
        return "reflection"

    attempt_count = state.get("attempt_count", 1)
    max_attempts = state.get("max_attempts", 3)
    if attempt_count < max_attempts:
        return "retry"

    return "failed"


async def retry_node(state: AgentState):
    return {
        "attempt_count": state.get("attempt_count", 1) + 1,
        "status": "retrying",
        "error": None
    }


async def failed_node(state: AgentState):
    return {
        "status": "failed",
        "final_answer": (
            "I could not complete this task after "
            "the maximum number of attempts."
        )
    }


def create_agent_graph():
    workflow = StateGraph(AgentState)

    workflow.add_node("planner", planner_node)
    workflow.add_node("reasoning", reasoning_node)
    workflow.add_node("tool_execution", tool_execution_node)
    workflow.add_node("reflection", reflection_node)
    workflow.add_node("retry", retry_node)
    workflow.add_node("failed", failed_node)
    workflow.add_node(
        "approval_required",
        lambda state: {
            "status": "approval_required",
            "final_answer": (
                "This task requires human approval before execution."
            )
        }
    )
    workflow.add_node(
        "rejected",
        lambda state: {
            "status": "rejected",
            "final_answer": (
                "The proposed plan was not suitable for execution."
            )
        }
    )

    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "reasoning")
    workflow.add_conditional_edges(
        "reasoning",
        route_after_reasoning,
        {
            "assistant": "tool_execution",
            "approval_required": "approval_required",
            "rejected": "rejected"
        }
    )
    workflow.add_conditional_edges(
        "tool_execution",
        route_after_execution,
        {
            "retry": "retry",
            "failed": "failed",
            "reflection": "reflection"
        }
    )
    workflow.add_edge("retry", "tool_execution")
    workflow.add_edge("reflection", END)
    workflow.add_edge("failed", END)
    workflow.add_edge("approval_required", END)
    workflow.add_edge("rejected", END)

    return workflow.compile()


agent_graph = create_agent_graph()


async def run_workflow(user_task: str):
    if not user_task or not user_task.strip():
        raise ValueError("User task cannot be empty.")

    initial_state: AgentState = {
        "user_task": user_task,
        "status": "started",
        "execution_results": [],
        "error": None,
        "attempt_count": 1,
        "max_attempts": 3
    }

    try:
        return await agent_graph.ainvoke(
            initial_state,
            config={
                "recursion_limit": 10
            }
        )
    except GraphRecursionError:
        return {
            "user_task": user_task,
            "status": "stopped",
            "final_answer": (
                "The workflow stopped because it reached "
                "its maximum execution limit."
            ),
            "error": "Workflow recursion limit reached."
        }