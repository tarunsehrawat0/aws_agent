
from mcp import Client

from app.config import MCP_SERVER_URL


async def list_mcp_tools() -> list:
    """Discover tools exposed by the connected MCP server."""

    async with Client(MCP_SERVER_URL) as client:
        response = await client.list_tools()

        return [
            {
                "name": tool.name,
                "description": tool.description,
                "input_schema": tool.input_schema
            }
            for tool in response.tools
        ]


async def call_mcp_tool(
    tool_name: str,
    arguments: dict
) -> dict:
    """Call a tool exposed by the MCP server."""

    async with Client(MCP_SERVER_URL) as client:
        result = await client.call_tool(
            tool_name,
            arguments
        )

        content = []

        for block in result.content:
            if hasattr(block, "text"):
                content.append(block.text)

        return {
            "success": not result.is_error,
            "tool_name": tool_name,
            "structured_content": result.structured_content,
            "content": content
        }
