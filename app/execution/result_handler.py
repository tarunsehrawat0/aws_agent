
from datetime import datetime, timezone
from typing import Any


def process_tool_result(
    tool_name: str,
    result: dict
) -> dict:
    """Standardize a tool execution result."""

    if not isinstance(result, dict):
        result = {
            "success": False,
            "error": "Invalid tool response."
        }

    success = result.get("success", False)

    if success:
        return {
            "tool_name": tool_name,
            "status": "success",
            "observation": result.get("result"),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

    return {
        "tool_name": tool_name,
        "status": "failed",
        "error": result.get("error", "Unknown tool error."),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


def create_execution_summary(
    execution_history: list
) -> dict:
    """Create a summary of all tool executions."""

    successful = 0
    failed = 0

    for execution in execution_history:
        result = execution.get("result", {})

        if result.get("success"):
            successful += 1
        else:
            failed += 1

    return {
        "total_executions": len(execution_history),
        "successful_executions": successful,
        "failed_executions": failed,
        "execution_history": execution_history
    }
