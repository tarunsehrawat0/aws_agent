import inspect

from app.execution.tool_registry import get_tool
from app.governance.permissions import check_tool_permission
from app.governance.approval import (
    requires_approval,
    request_approval
)
from app.governance.audit import log_event


async def execute_tool(
    tool_name: str,
    arguments: dict,
    agent_name: str = "general"
) -> dict:
    """Execute a tool only if the agent has permission."""

    if not isinstance(arguments, dict):
        return {
            "success": False,
            "error": "Tool arguments must be a dictionary."
        }

    try:
        check_tool_permission(agent_name, tool_name)

        if requires_approval(tool_name):
            approval = request_approval(
                action="tool_execution",
                details={
                    "tool_name": tool_name,
                    "arguments": arguments,
                    "agent_name": agent_name
                }
            )

            log_event(
                event_type="approval_requested",
                details={
                    "approval_id": approval["approval_id"],
                    "tool_name": tool_name,
                    "agent_name": agent_name
                }
            )

            return {
                "success": False,
                "approval_required": True,
                "approval_id": approval["approval_id"],
                "message": (
                    "Human approval is required before executing "
                    "this tool."
                )
            }

        tool = get_tool(tool_name)

        if tool is None:
            raise ValueError(f"Tool '{tool_name}' was not found.")

        handler = tool["handler"]
        result = handler(**arguments)

        if inspect.isawaitable(result):
            result = await result

        log_event(
            event_type="tool_executed",
            details={
                "tool_name": tool_name,
                "agent_name": agent_name,
                "status": "success"
            }
        )

        return {
            "success": True,
            "tool_name": tool_name,
            "agent_name": agent_name,
            "result": result
        }

    except Exception as error:
        log_event(
            event_type="tool_execution_failed",
            details={
                "tool_name": tool_name,
                "agent_name": agent_name,
                "error": str(error)
            }
        )

        return {
            "success": False,
            "tool_name": tool_name,
            "agent_name": agent_name,
            "error": str(error)
        }
