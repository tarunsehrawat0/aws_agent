
from typing import Callable, Any
from app.tools.calculator_tool import calculate


# Stores all tools available to the agent
TOOL_REGISTRY = {}


def register_tool(
    name: str,
    description: str,
    parameters: dict,
    handler: Callable
):
    """Register a new tool."""

    if name in TOOL_REGISTRY:
        raise ValueError(f"Tool already registered: {name}")

    if not callable(handler):
        raise ValueError("Tool handler must be callable.")

    TOOL_REGISTRY[name] = {
        "name": name,
        "description": description,
        "parameters": parameters,
        "handler": handler
    }


def get_tool(name: str):
    """Get a registered tool by name."""

    return TOOL_REGISTRY.get(name)


def list_tools():
    """Return tool information without exposing handlers."""

    return [
        {
            "name": tool["name"],
            "description": tool["description"],
            "parameters": tool["parameters"]
        }
        for tool in TOOL_REGISTRY.values()
    ]


def get_all_tool_names():
    """Return the names of registered tools."""

    return list(TOOL_REGISTRY.keys())


register_tool(
    name="calculator",
    description="Performs mathematical calculations using a mathematical expression.",
    parameters={
        "type": "object",
        "properties": {
            "expression": {
                "type": "string",
                "description": "Expression such as 100 + 200 * 3"
            }
        },
        "required": ["expression"],
        "additionalProperties": False
    },
    handler=calculate
)
