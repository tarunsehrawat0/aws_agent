import asyncio
from unittest.mock import AsyncMock, patch

from app.orchestration import specialist_agents


def test_coding_agent():
    async def run_test():
        with patch.object(
            specialist_agents,
            "generate_response",
            new_callable=AsyncMock,
            return_value="def reverse_string(value): return value[::-1]"
        ) as generate_response:
            result = await specialist_agents.run_specialist_agent(
                "coding",
                "Write a Python function to reverse a string."
            )

        generate_response.assert_awaited_once()
        assert isinstance(result, str)
        assert result

    asyncio.run(run_test())


def test_general_agent():
    async def run_test():
        with patch.object(
            specialist_agents,
            "generate_response",
            new_callable=AsyncMock,
            return_value="An AI agent perceives, reasons, and acts."
        ) as generate_response:
            result = await specialist_agents.run_specialist_agent(
                "general",
                "Explain what an AI agent is."
            )

        generate_response.assert_awaited_once()
        assert isinstance(result, str)
        assert result

    asyncio.run(run_test())