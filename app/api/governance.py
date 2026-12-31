from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.governance.skills import (
    get_skill,
    list_skills,
    register_skill
)

from app.governance.permissions import (
    get_agent_permissions,
    AGENT_PERMISSIONS
)


router = APIRouter(
    prefix="/governance",
    tags=["Governance"]
)


class SkillRequest(BaseModel):
    skill_name: str
    name: str
    description: str
    instructions: str
    allowed_tools: list[str] = Field(default_factory=list)


@router.get("/skills")
def get_all_skills():
    return {
        "skills": list_skills()
    }


@router.get("/skills/{skill_name}")
def get_skill_details(skill_name: str):
    try:
        return get_skill(skill_name)
    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


@router.post("/skills")
def create_skill(request: SkillRequest):
    try:
        return register_skill(
            skill_name=request.skill_name,
            name=request.name,
            description=request.description,
            instructions=request.instructions,
            allowed_tools=request.allowed_tools
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.get("/permissions")
def get_all_permissions():
    return {
        "permissions": AGENT_PERMISSIONS
    }


@router.get("/permissions/{agent_name}")
def get_agent_permission_details(agent_name: str):
    if agent_name not in AGENT_PERMISSIONS:
        raise HTTPException(
            status_code=404,
            detail=f"Agent '{agent_name}' not found."
        )

    return {
        "agent": agent_name,
        "allowed_tools": get_agent_permissions(agent_name)
    }
