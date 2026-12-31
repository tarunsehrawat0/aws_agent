import asyncio
from unittest.mock import AsyncMock, patch

from app.orchestration import handoffs


def test_coding_handoff():
    async def run_test():
        selection = {
            "agent": "coding",
            "reason": "The task requires programming."
        }
        with (
            patch.object(
                handoffs,
                "select_specialist",
                new_callable=AsyncMock,
                return_value=selection
            ) as select_specialist,
            patch.object(
                handoffs,
                "run_specialist_agent",
                new_callable=AsyncMock,
                return_value="def reverse_string(value): return value[::-1]"
            ) as run_specialist
        ):
            result = await handoffs.handoff_task(
                "Write Python code to reverse a string."
            )

        select_specialist.assert_awaited_once_with(
            "Write Python code to reverse a string."
        )
        run_specialist.assert_awaited_once_with(
            "coding",
            "Write Python code to reverse a string."
        )
        assert result == {
            "selected_agent": "coding",
            "handoff_reason": "The task requires programming.",
            "result": "def reverse_string(value): return value[::-1]",
            "status": "completed"
        }

    asyncio.run(run_test())


def test_research_handoff():
    async def run_test():
        selection = {
            "agent": "research",
            "reason": "The task requires research."
        }
        with (
            patch.object(
                handoffs,
                "select_specialist",
                new_callable=AsyncMock,
                return_value=selection
            ) as select_specialist,
            patch.object(
                handoffs,
                "run_specialist_agent",
                new_callable=AsyncMock,
                return_value="Research summary."
            ) as run_specialist
        ):
            result = await handoffs.handoff_task(
                "Research the applications of AI in cybersecurity."
            )

        select_specialist.assert_awaited_once_with(
            "Research the applications of AI in cybersecurity."
        )
        run_specialist.assert_awaited_once_with(
            "research",
            "Research the applications of AI in cybersecurity."
        )
        assert result == {
            "selected_agent": "research",
            "handoff_reason": "The task requires research.",
            "result": "Research summary.",
            "status": "completed"
        }

    asyncio.run(run_test())
    