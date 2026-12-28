from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from app.intelligence.llm import generate_response
from app.intelligence.planner import create_plan
from app.intelligence.reasoning import evaluate_plan
from app.intelligence.reflection import review_result
from app.intelligence.react_engine import run_agent
from app.execution.agent_loop import run_agent_loop
from app.execution.tool_executor import execute_tool
from app.execution.tool_registry import list_tools

app = FastAPI(
    title="General AI Agent",
    description="Seven Layer AI Agent System",
    version="1.0.0"
)


class ChatRequest(BaseModel):
    message: str = Field(examples=["Hello"])


class PlanRequest(BaseModel):
    task: str


class ReflectionRequest(BaseModel):
    task: str
    result: str


class AgentRequest(BaseModel):
    task: str


class AgentLoopRequest(BaseModel):
    task: str


class ToolExecutionRequest(BaseModel):
    model_config = {
        "json_schema_extra": {
            "example": {
                "tool_name": "calculator",
                "arguments": {"expression": "10 + 20"}
            }
        }
    }

    tool_name: str
    arguments: dict[str, Any]


@app.get("/")
def home():
    return {
        "application": "General AI Agent",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/tools")
def get_available_tools():
    tools = list_tools()
    return {
        "total_tools": len(tools),
        "tools": tools
    }


@app.post("/tools/execute")
async def execute_registered_tool(request: ToolExecutionRequest):
    result = await execute_tool(request.tool_name, request.arguments)
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["error"])
    return {
        **result
    }


@app.post("/chat")
async def chat(request: ChatRequest):

    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    try:
        answer = await generate_response(request.message)

        return {
            "user_message": request.message,
            "agent_response": answer
        }

    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )


@app.post("/agent/run")
async def run_agent_task(request: AgentRequest):
    if not request.task.strip():
        raise HTTPException(
            status_code=400,
            detail="Task cannot be empty."
        )

    try:
        return await run_agent(request.task)
    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )


@app.post("/agent/execute")
async def execute_agent(request: AgentLoopRequest):
    if not request.task.strip():
        raise HTTPException(
            status_code=400,
            detail="Task cannot be empty."
        )

    try:
        return await run_agent_loop(request.task)
    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )


@app.post("/reason")
async def reason_about_task(request: PlanRequest):
    if not request.task.strip():
        raise HTTPException(
            status_code=400,
            detail="Task cannot be empty."
        )

    try:
        plan = await create_plan(request.task)
        evaluation = await evaluate_plan(request.task, plan)
        return {
            "task": request.task,
            "plan": plan,
            "reasoning": evaluation
        }
    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )


@app.post("/plan")
async def plan_task(request: PlanRequest):
    if not request.task.strip():
        raise HTTPException(
            status_code=400,
            detail="Task cannot be empty."
        )

    try:
        plan = await create_plan(request.task)
        return {
            "original_task": request.task,
            "plan": plan
        }
    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )


@app.post("/reflect")
async def reflect_on_result(request: ReflectionRequest):
    if not request.task.strip() or not request.result.strip():
        raise HTTPException(
            status_code=400,
            detail="Task and result cannot be empty."
        )

    try:
        reflection = await review_result(request.task, request.result)
        return {
            "task": request.task,
            "agent_result": request.result,
            "reflection": reflection
        }
    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )