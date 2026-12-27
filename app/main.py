from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from app.intelligence.llm import generate_response
from app.intelligence.planner import create_plan
from app.intelligence.reasoning import evaluate_plan
from app.intelligence.reflection import review_result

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


@app.get("/")
def home():
    return {
        "application": "General AI Agent",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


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