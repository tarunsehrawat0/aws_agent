# app/governance/permissions.py

AGENT_PERMISSIONS = {
    "general": [
        "calculator",
        "web_search",
        "github_search"
    ],
    "research": [
        "web_search",
        "github_search"
    ],
    "coding": [
        "calculator",
        "github_search"
    ],
    "data_analysis": [
        "calculator"
    ],
}


def get_agent_permissions(agent_name: str) -> list:
    """Return the tools allowed for an agent."""
    if agent_name not in AGENT_PERMISSIONS:
        return []

    return AGENT_PERMISSIONS[agent_name]


def has_permission(agent_name: str, tool_name: str) -> bool:
    """Check whether an agent can use a specific tool."""
    allowed_tools = get_agent_permissions(agent_name)
    return tool_name in allowed_tools


def check_tool_permission(agent_name: str, tool_name: str) -> None:
    """Raise an error if the agent is not allowed to use a tool."""
    if not has_permission(agent_name, tool_name):
        raise PermissionError(
            f"Agent '{agent_name}' is not allowed to use '{tool_name}'."
        )