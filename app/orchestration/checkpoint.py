from pathlib import Path

from langgraph.checkpoint.sqlite.aio import (
    AsyncSqliteSaver
)

CHECKPOINT_DIR = Path("data")
CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)

CHECKPOINT_DB = CHECKPOINT_DIR / "workflow_checkpoints.db"


async def create_checkpointer():

    connection_string = str(CHECKPOINT_DB)

    checkpointer = AsyncSqliteSaver.from_conn_string(
        connection_string
    )

    return checkpointer