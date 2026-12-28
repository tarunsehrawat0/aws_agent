
import inspect

from app.execution.tool_registry import get_tool


async def execute_tool(
    tool_name: str,
    arguments: dict
) -> dict:
    """
    Find and execute a registered tool safely.
    """

    if not isinstance(arguments, dict):
        return {
            "success": False,
            "error": "Tool arguments must be a dictionary."
        }

    tool = get_tool(tool_name)

    if tool is None:
        return {
            "success": False,
            "error": f"Tool '{tool_name}' is not available."
        }

    handler = tool["handler"]

    try:
        # Execute synchronous or asynchronous tools.
        if inspect.iscoroutinefunction(handler):
            result = await handler(**arguments)
        else:
            result = handler(**arguments)

        return {
            "success": True,
            "tool_name": tool_name,
            "result": result
        }

    except Exception as error:
        print(f"Tool execution error: {error}")

        return {
            "success": False,
            "tool_name": tool_name,
            "error": str(error)
        }
