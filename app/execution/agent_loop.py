
import json

from openai import AsyncOpenAI

from app.config import OPENAI_API_KEY, OPENAI_MODEL
from app.execution.result_handler import (
    process_tool_result,
    create_execution_summary
)
from app.execution.tool_registry import list_tools
from app.execution.tool_executor import execute_tool
from app.reliability.logging_config import logger

client = AsyncOpenAI(api_key=OPENAI_API_KEY)

MAX_TOOL_ROUNDS = 5


def get_openai_tools():
    """Convert registered tools into OpenAI function tools."""

    tools = []

    for tool in list_tools():
        tools.append({
            "type": "function",
            "name": tool["name"],
            "description": tool["description"],
            "parameters": tool["parameters"],
            "strict": True
        })

    return tools


async def run_agent_loop(user_task: str) -> dict:
    """Run the model, execute selected tools and observe results."""

    logger.info("Agent execution started")

    conversation = [
        {
            "role": "user",
            "content": user_task
        }
    ]

    tools = get_openai_tools()
    execution_history = []

    try:
        for round_number in range(MAX_TOOL_ROUNDS):

            response = await client.responses.create(
                model=OPENAI_MODEL,
                instructions=(
                    "You are a helpful AI agent. "
                    "Use available tools when they are useful. "
                    "Never claim a tool was used unless it was executed. "
                    "Explain results clearly. "
                    "If a tool fails, explain the failure honestly."
                ),
                input=conversation,
                tools=tools,
                tool_choice="auto"
            )

            # Find tool calls requested by the model.
            function_calls = [
                item for item in response.output
                if item.type == "function_call"
            ]

            # No more tool calls: return the final answer.
            if not function_calls:
                logger.info("Agent execution completed")
                return {
                    "status": "completed",
                    "answer": response.output_text,
                    "execution_summary": create_execution_summary(
                        execution_history
                    )
                }

            # Preserve the model's output before returning tool results.
            conversation.extend(response.output)

            # Execute each requested tool.
            for function_call in function_calls:

                arguments = json.loads(function_call.arguments)

                result = await execute_tool(
                    function_call.name,
                    arguments
                )
                if result.get("success"):
                    logger.info(
                        "Tool executed: %s",
                        function_call.name
                    )
                elif not result.get("approval_required"):
                    logger.warning(
                        "Tool execution failed: %s",
                        function_call.name
                    )

                processed_result = process_tool_result(
                    function_call.name,
                    result
                )

                execution_history.append({
                    "tool_name": function_call.name,
                    "arguments": arguments,
                    "result": result
                })

                conversation.append({
                    "type": "function_call_output",
                    "call_id": function_call.call_id,
                    "output": json.dumps(processed_result)
                })

        return {
            "status": "limit_reached",
            "answer": "The agent reached its maximum tool-call rounds.",
            "execution_summary": create_execution_summary(
                execution_history
            )
        }

    except Exception as error:
        print(f"Agent loop error: {error}")
        raise RuntimeError(
            "Unable to complete the agent workflow."
        ) from error
