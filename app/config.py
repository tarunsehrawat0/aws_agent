import os
from dotenv import load_dotenv

load_dotenv(override=True)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

MCP_SERVER_URL = os.getenv(
    "MCP_SERVER_URL",
    "http://127.0.0.1:8002/mcp"
)
OPENAI_EMBEDDING_MODEL = os.getenv(
    "OPENAI_EMBEDDING_MODEL",
    "text-embedding-3-small"
)

if not OPENAI_API_KEY:
    raise ValueError("OpenAI API key not found. Check your .env file.")
if not TAVILY_API_KEY:
    raise ValueError("Tavily API key not found. Check your .env file.")
if not MCP_SERVER_URL:
    raise ValueError("MCP server URL not found. Check your .env file.")
if not OPENAI_EMBEDDING_MODEL:
    raise ValueError("OpenAI embedding model not found. Check your .env file.")