import asyncio

import pytest

from app.orchestration import multi_agent


def test_multi_agent_workflow_pauses_and_resumes(
    monkeypatch,
    tmp_path
):
    (tmp_path / "data").mkdir()
    monkeypatch.chdir(tmp_path)

    async def select_specialist(_task):
        return {
            "agent": "research",
            "reason": "The task requires research."
        }

    specialist_calls = []

    async def run_specialist_agent(agent_name, task):
        specialist_calls.append((agent_name, task))
        return "Research complete."

    monkeypatch.setattr(
        multi_agent,
        "select_specialist",
        select_specialist
    )
    monkeypatch.setattr(
        multi_agent,
        "run_specialist_agent",
        run_specialist_agent
    )

    started = asyncio.run(
        multi_agent.start_multi_agent_workflow(
            "Research this topic.",
            "pause-resume-test"
        )
    )

    assert started == {
        "thread_id": "pause-resume-test",
        "status": "agent_selected",
        "selected_agent": "research",
        "handoff_reason": "The task requires research.",
        "next_steps": "Specialist execution is paused."
    }
    assert specialist_calls == []

    resumed = asyncio.run(
        multi_agent.resume_multi_agent_workflow(
            "pause-resume-test"
        )
    )

    assert resumed == {
        "thread_id": "pause-resume-test",
        "status": "completed",
        "selected_agent": "research",
        "final_answer": "Research complete."
    }
    assert specialist_calls == [
        ("research", "Research this topic.")
    ]


@pytest.mark.parametrize(
    ("workflow", "args", "message"),
    [
        (
            multi_agent.start_multi_agent_workflow,
            ("  ", "thread-1"),
            "User task cannot be empty."
        ),
        (
            multi_agent.start_multi_agent_workflow,
            ("task", "  "),
            "Thread ID cannot be empty."
        ),
        (
            multi_agent.resume_multi_agent_workflow,
            ("  ",),
            "Thread ID cannot be empty."
        )
    ]
)
def test_multi_agent_workflow_rejects_empty_input(
    workflow,
    args,
    message
):
    with pytest.raises(ValueError, match=message):
        asyncio.run(workflow(*args))
