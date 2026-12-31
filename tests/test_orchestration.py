import asyncio

import pytest
from langgraph.errors import GraphRecursionError

from app.orchestration import graph


@pytest.mark.parametrize(
    ("reasoning", "expected_status", "expected_answer"),
    [
        (
            {
                "needs_human_approval": True,
                "plan_is_suitable": True
            },
            "approval_required",
            "This task requires human approval before execution."
        ),
        (
            {
                "needs_human_approval": False,
                "plan_is_suitable": False
            },
            "rejected",
            "The proposed plan was not suitable for execution."
        ),
        (
            {
                "needs_human_approval": False,
                "plan_is_suitable": True
            },
            "completed",
            "Reflection complete."
        )
    ]
)
def test_agent_graph_routes_after_reasoning(
    monkeypatch,
    reasoning,
    expected_status,
    expected_answer
):
    async def create_plan(_task):
        return {"steps": ["test step"]}

    async def evaluate_plan(_task, _plan):
        return reasoning

    calls = []

    async def run_agent_loop(task):
        calls.append(("execution", task))
        return {"result": "Task completed."}

    async def generate_response(prompt):
        calls.append(("reflection", prompt))
        return "Reflection complete."

    monkeypatch.setattr(graph, "create_plan", create_plan)
    monkeypatch.setattr(graph, "evaluate_plan", evaluate_plan)
    monkeypatch.setattr(graph, "run_agent_loop", run_agent_loop)
    monkeypatch.setattr(graph, "generate_response", generate_response)

    result = asyncio.run(
        graph.create_agent_graph().ainvoke({"user_task": "test task"})
    )

    assert result["status"] == expected_status
    assert result["final_answer"] == expected_answer
    if expected_status == "completed":
        assert result["execution_results"] == [{"result": "Task completed."}]
        assert result["reflection"] == "Reflection complete."
        assert [call[0] for call in calls] == ["execution", "reflection"]
    else:
        assert calls == []


def test_agent_graph_retries_execution_until_success(monkeypatch):
    async def create_plan(_task):
        return {"steps": ["test step"]}

    async def evaluate_plan(_task, _plan):
        return {
            "needs_human_approval": False,
            "plan_is_suitable": True
        }

    execution_attempts = 0

    async def run_agent_loop(_task):
        nonlocal execution_attempts
        execution_attempts += 1
        if execution_attempts < 3:
            raise RuntimeError("temporary execution failure")
        return {"result": "Task completed."}

    async def generate_response(_prompt):
        return "Reflection complete."

    monkeypatch.setattr(graph, "create_plan", create_plan)
    monkeypatch.setattr(graph, "evaluate_plan", evaluate_plan)
    monkeypatch.setattr(graph, "run_agent_loop", run_agent_loop)
    monkeypatch.setattr(graph, "generate_response", generate_response)

    result = asyncio.run(graph.run_workflow("test task"))

    assert execution_attempts == 3
    assert result["attempt_count"] == 3
    assert result["status"] == "completed"
    assert result["reflection"] == "Reflection complete."


def test_agent_graph_stops_after_maximum_execution_attempts(monkeypatch):
    async def create_plan(_task):
        return {"steps": ["test step"]}

    async def evaluate_plan(_task, _plan):
        return {
            "needs_human_approval": False,
            "plan_is_suitable": True
        }

    execution_attempts = 0

    async def run_agent_loop(_task):
        nonlocal execution_attempts
        execution_attempts += 1
        raise RuntimeError("persistent execution failure")

    async def unexpected_reflection(_prompt):
        raise AssertionError("Reflection must not run after failed execution.")

    monkeypatch.setattr(graph, "create_plan", create_plan)
    monkeypatch.setattr(graph, "evaluate_plan", evaluate_plan)
    monkeypatch.setattr(graph, "run_agent_loop", run_agent_loop)
    monkeypatch.setattr(graph, "generate_response", unexpected_reflection)

    result = asyncio.run(graph.run_workflow("test task"))

    assert execution_attempts == 3
    assert result["attempt_count"] == 3
    assert result["status"] == "failed"
    assert result["final_answer"] == (
        "I could not complete this task after "
        "the maximum number of attempts."
    )
    assert result["error"] == "persistent execution failure"


@pytest.mark.parametrize("user_task", ["", "  ", None])
def test_run_workflow_rejects_empty_task(user_task):
    with pytest.raises(ValueError, match="User task cannot be empty."):
        asyncio.run(graph.run_workflow(user_task))


def test_run_workflow_passes_recursion_limit(monkeypatch):
    async def invoke(initial_state, config):
        assert initial_state["user_task"] == "test task"
        assert config == {"recursion_limit": 10}
        return {"status": "completed"}

    monkeypatch.setattr(graph.agent_graph, "ainvoke", invoke)

    result = asyncio.run(graph.run_workflow("test task"))

    assert result == {"status": "completed"}


def test_run_workflow_returns_controlled_result_on_recursion_limit(monkeypatch):
    async def invoke(_initial_state, config):
        assert config == {"recursion_limit": 10}
        raise GraphRecursionError("recursion limit reached")

    monkeypatch.setattr(graph.agent_graph, "ainvoke", invoke)

    result = asyncio.run(graph.run_workflow("test task"))

    assert result == {
        "user_task": "test task",
        "status": "stopped",
        "final_answer": (
            "The workflow stopped because it reached "
            "its maximum execution limit."
        ),
        "error": "Workflow recursion limit reached."
    }
