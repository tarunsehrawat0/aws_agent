from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from app.intelligence.llm import generate_response
from app.intelligence.planner import create_plan
from app.intelligence.reasoning import evaluate_plan
from app.intelligence.reflection import review_result
from app.intelligence.react_engine import run_agent
from app.execution.agent_loop import run_agent_loop
from app.execution.tool_executor import execute_tool
from app.execution.tool_registry import list_tools
from app.integration.api_client import APIClient
from app.integration.mcp_client import (
    list_mcp_tools,
    call_mcp_tool
)
from app.knowledge.memory_manager import (
    initialize_memory,
    remember_message,
    get_conversation_memory,
    clear_conversation_memory
)
from app.knowledge.context_builder import build_conversation_context

from app.knowledge.memory_manager import (
    remember_message,
    get_conversation_memory
)

from app.intelligence.llm import generate_response_with_context

from app.knowledge.memory_manager import remember_message_with_embedding
from app.knowledge.semantic_search import search_semantic_memory
from app.api.governance import router as governance_router

app = FastAPI(
    title="General AI Agent",
    description="Seven Layer AI Agent System",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(governance_router)

from app.orchestration.graph import run_workflow
from app.orchestration.multi_agent import (
    run_multi_agent_workflow,
    start_multi_agent_workflow,
    resume_multi_agent_workflow,
    get_workflow_history
)
from app.orchestration.collaboration import (
    collaborate_agents
)
from app.orchestration.collaboration import (
    dynamic_collaboration
)
from app.governance.approval import (
    request_approval,
    get_approval,
    approve_request,
    reject_request
)
from app.governance.audit import (
    initialize_audit_database,
    log_event,
    get_audit_logs
)


initialize_memory()
initialize_audit_database()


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

class MCPToolRequest(BaseModel):
    tool_name: str
    arguments: dict = {}  

class MemoryRequest(BaseModel):
    session_id: str
    role: str
    content: str

class MemoryChatRequest(BaseModel):
    session_id: str
    message: str


class SemanticSearchRequest(BaseModel):
    session_id: str
    query: str
    top_k: int = Field(default=5, gt=0)

class WorkflowRequest(BaseModel):
    task: str


class MultiAgentStartRequest(BaseModel):
    task: str
    thread_id: str


class WorkflowResumeRequest(BaseModel):
    thread_id: str


class AuditLogRequest(BaseModel):
    event_type: str
    details: dict
    session_id: str = None


class ApprovalRequestModel(BaseModel):
    action: str
    details: str


class ApprovalDecisionModel(BaseModel):
    approval_id: str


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


@app.post("/memory/semantic-search")
async def semantic_memory_search(request: SemanticSearchRequest):
    try:
        results = await search_semantic_memory(
            session_id=request.session_id,
            query=request.query,
            top_k=request.top_k
        )

        return {
            "success": True,
            "query": request.query,
            "total_results": len(results),
            "results": results
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error
    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        ) from error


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
@app.get("/integration/test-api")
async def test_external_api():

    client = APIClient(
        base_url="https://jsonplaceholder.typicode.com"
    )

    try:
        result = await client.get("/posts/1")

        return {
            "status": "success",
            "message": "External API connected successfully.",
            "data": result
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"External API request failed: {str(error)}"
        )

@app.get("/integration/mcp/tools")
async def get_mcp_tools():

    try:
        tools = await list_mcp_tools()

        return {
            "total_tools": len(tools),
            "tools": tools
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"MCP connection failed: {str(error)}"
        )


@app.post("/integration/mcp/execute")
async def execute_mcp_tool(request: MCPToolRequest):

    try:
        result = await call_mcp_tool(
            request.tool_name,
            request.arguments
        )

        if not result["success"]:
            raise HTTPException(
                status_code=400,
                detail=result["content"]
            )

        return result

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"MCP tool execution failed: {str(error)}"
        )

@app.post("/memory/message")
def save_memory(request: MemoryRequest):
    try:
        return remember_message(
            request.session_id,
            request.role,
            request.content
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.get("/memory/{session_id}")
def read_memory(session_id: str):
    return get_conversation_memory(session_id)


@app.delete("/memory/{session_id}")
def delete_memory(session_id: str):
    return clear_conversation_memory(session_id)

@app.post("/agent/chat-memory")
async def chat_with_memory(request: MemoryChatRequest):

    if not request.session_id.strip():
        raise HTTPException(
            status_code=400,
            detail="Session ID cannot be empty."
        )

    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    try:
        context = build_conversation_context(
            request.session_id,
            request.message
        )

        relevant_memories = await search_semantic_memory(
            request.session_id,
            request.message
        )
        current_message = context.pop()
        existing_messages = {
            (message["role"], message["content"])
            for message in context
            if message["role"] in ("user", "assistant")
        }
        for memory in relevant_memories:
            memory_message = (memory["role"], memory["content"])
            if memory_message not in existing_messages:
                context.append({
                    "role": memory["role"],
                    "content": memory["content"]
                })
                existing_messages.add(memory_message)
        context.append(current_message)

        answer = await generate_response_with_context(context)

        await remember_message_with_embedding(
            request.session_id,
            "user",
            request.message
        )

        await remember_message_with_embedding(
            request.session_id,
            "assistant",
            answer
        )

        return {
            "session_id": request.session_id,
            "user_message": request.message,
            "agent_response": answer,
            "memory_used": True
        }

    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )

@app.post("/workflow/run")
async def execute_workflow(request: WorkflowRequest):

    if not request.task.strip():
        raise HTTPException(
            status_code=400,
            detail="Task cannot be empty."
        )

    try:
        result = await run_workflow(request.task)

        return {
            "success": result.get("status") == "completed",
            "status": result.get("status"),
            "task": result.get("user_task"),
            "answer": result.get("final_answer"),
            "error": result.get("error")
        }

    except Exception as error:
        print(f"Workflow error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Workflow execution failed."
        )

@app.post("/multi-agent/run")
async def run_multi_agent(task: str):

    try:
        result = await run_multi_agent_workflow(task)

        return {
            "success": True,
            "status": result.get("status"),
            "selected_agent": result.get("selected_agent"),
            "handoff_reason": result.get("handoff_reason"),
            "answer": result.get("final_answer")
        }

    except Exception as error:

        return {
            "success": False,
            "status": "failed",
            "error": str(error)
        }


@app.post("/workflow/start")
async def start_workflow(request: MultiAgentStartRequest):

    try:
        result = await start_multi_agent_workflow(
            request.task,
            request.thread_id
        )

        return {
            "success": True,
            **result
        }

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@app.post("/workflow/resume")
async def resume_workflow(request: WorkflowResumeRequest):

    try:
        result = await resume_multi_agent_workflow(
            request.thread_id
        )

        return {
            "success": True,
            **result
        }

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@app.get("/workflow/history/{thread_id}")
async def workflow_history(thread_id: str):

    try:
        return await get_workflow_history(thread_id)

    except Exception as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


@app.post("/multi-agent/collaborate")
async def multi_agent_collaborate(task: str):

    try:
        result = await collaborate_agents(task)

        return {
            "success": True,
            **result
        }

    except Exception as error:
        return {
            "success": False,
            "status": "failed",
            "error": str(error)
        }

@app.post("/multi-agent/dynamic")
async def run_dynamic_collaboration(task: str):

    try:
        result = await dynamic_collaboration(task)

        return {
            "success": True,
            **result
        }

    except Exception as error:
        return {
            "success": False,
            "status": "failed",
            "error": str(error)
        }

@app.post("/approval/request")
async def create_approval(
    request: ApprovalRequestModel
):

    result = request_approval(
        request.action,
        request.details
    )

    return {
        "success": True,
        "approval": result
    }

@app.post("/approval/approve")
async def approve_action(
    request: ApprovalDecisionModel
):

    try:
        result = approve_request(request.approval_id)

        return {
            "success": True,
            "approval": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

@app.post("/approval/reject")
async def reject_action(
    request: ApprovalDecisionModel
):

    try:
        result = reject_request(request.approval_id)

        return {
            "success": True,
            "approval": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@app.post("/audit/log")
async def create_audit_log(request: AuditLogRequest):

    log_id = log_event(
        event_type=request.event_type,
        details=request.details,
        session_id=request.session_id
    )

    return {
        "success": True,
        "log_id": log_id
    }


@app.get("/audit/logs")
async def read_audit_logs(limit: int = 50):

    return {
        "success": True,
        "logs": get_audit_logs(limit)
    }

@app.post("/approval/approve")
async def approve_action(
    request: ApprovalDecisionModel
):

    try:
        result = approve_request(request.approval_id)

        return {
            "success": True,
            "approval": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )