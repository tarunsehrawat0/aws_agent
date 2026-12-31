from mcp.server import MCPServer

mcp = MCPServer("AWS AI Agent Demo")


@mcp.tool()
def multiply_numbers(a: float, b: float) -> float:
    """Multiply two numbers and return the result."""
    return a * b


@mcp.tool()
def get_agent_status() -> str:
    """Return the status of the demonstration AI agent."""
    return "The demonstration AI agent is running."


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8002
    )
