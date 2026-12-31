from contextlib import asynccontextmanager

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

from app.orchestration.state import AgentState

from app.orchestration.supervisor import (
    select_specialist
)

from app.orchestration.specialist_agents import (
    run_specialist_agent
)


# NODE 1: Supervisor
async def supervisor_node(state: AgentState):

    task = state.get("user_task", "")

    selection = await select_specialist(task)

    return {
        "selected_agent": selection["agent"],
        "handoff_reason": selection["reason"],
        "status": "agent_selected"
    }


# NODE 2: Specialist Agent
async def specialist_node(state: AgentState):

    task = state.get("user_task", "")
    agent_name = state.get("selected_agent", "general")

    result = await run_specialist_agent(
        agent_name,
        task
    )

    return {
        "agent_results": {
            agent_name: result
        },
        "final_answer": result,
        "status": "completed"
    }


# CREATE GRAPH
@asynccontextmanager
async def create_multi_agent_graph(
    pause_before_specialist=False
):

    async with AsyncSqliteSaver.from_conn_string(
        "data/workflow_checkpoints.db"
    ) as checkpointer:
        workflow = StateGraph(AgentState)

        workflow.add_node("supervisor", supervisor_node)
        workflow.add_node("specialist", specialist_node)

        workflow.add_edge(START, "supervisor")
        workflow.add_edge("supervisor", "specialist")
        workflow.add_edge("specialist", END)

        graph = workflow.compile(
            checkpointer=checkpointer,
            interrupt_before=(
                ["specialist"]
                if pause_before_specialist
                else []
            )
        )

        yield graph


# RUN GRAPH
async def run_multi_agent_workflow(user_task: str):

    if not user_task or not user_task.strip():
        raise ValueError("User task cannot be empty.")

    async with create_multi_agent_graph() as graph:
        result = await graph.ainvoke(
            {
                "user_task": user_task,
                "status": "started",
                "execution_results": [],
                "agent_results": {},
                "error": None
            },
            config={
                "configurable": {
                    "thread_id": "multi-agent-session-1"
                }
            }
        )

        return result


async def start_multi_agent_workflow(
    user_task: str,
    thread_id: str
):
    if not user_task or not user_task.strip():
        raise ValueError("User task cannot be empty.")

    if not thread_id or not thread_id.strip():
        raise ValueError("Thread ID cannot be empty.")

    async with create_multi_agent_graph(
        pause_before_specialist=True
    ) as graph:
        config = {
            "configurable": {
                "thread_id": thread_id
            }
        }

        result = await graph.ainvoke(
            {
                "user_task": user_task,
                "status": "started",
                "execution_results": [],
                "agent_results": {},
                "error": None
            },
            config=config
        )

        return {
            "thread_id": thread_id,
            "status": result.get("status"),
            "selected_agent": result.get("selected_agent"),
            "handoff_reason": result.get("handoff_reason"),
            "next_steps": "Specialist execution is paused."
        }


async def resume_multi_agent_workflow(thread_id: str):

    if not thread_id or not thread_id.strip():
        raise ValueError("Thread ID cannot be empty.")

    async with create_multi_agent_graph(
        pause_before_specialist=True
    ) as graph:
        config = {
            "configurable": {
                "thread_id": thread_id
            }
        }

        saved_state = await graph.aget_state(config)

        if not saved_state or not saved_state.values:
            raise ValueError("Workflow not found.")

        if "specialist" not in saved_state.next:
            raise ValueError(
                "Workflow is not waiting for specialist execution."
            )

        result = await graph.ainvoke(
            None,
            config=config
        )

        return {
            "thread_id": thread_id,
            "status": result.get("status"),
            "selected_agent": result.get("selected_agent"),
            "final_answer": result.get("final_answer")
        }


async def get_workflow_history(thread_id: str):

    if not thread_id or not thread_id.strip():
        raise ValueError("Thread ID cannot be empty.")

    async with create_multi_agent_graph() as graph:
        config = {
            "configurable": {
                "thread_id": thread_id
            }
        }

        current_state = await graph.aget_state(config)

        if not current_state or not current_state.values:
            raise ValueError("Workflow history not found.")

        history = []

        async for snapshot in graph.aget_state_history(config):
            history.append({
                "values": snapshot.values,
                "next": list(snapshot.next),
                "metadata": snapshot.metadata
            })

        return {
            "thread_id": thread_id,
            "current_state": current_state.values,
            "history": history,
            "total_checkpoints": len(history)
        }