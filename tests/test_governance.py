import pytest

from app.governance.permissions import (
    has_permission,
    get_agent_permissions,
    check_tool_permission
)

from app.governance.skills import (
    get_skill,
    list_skills,
    register_skill,
)


def test_agent_permissions():
    assert has_permission("research", "web_search")
    assert not has_permission("research", "calculator")


def test_get_agent_permissions():
    tools = get_agent_permissions("coding")

    assert "calculator" in tools
    assert "github_search" in tools


def test_permission_denied():
    with pytest.raises(PermissionError):
        check_tool_permission("research", "calculator")


def test_get_skill():
    skill = get_skill("coding")

    assert skill["name"] == "Coding Specialist"


def test_list_skills():
    skills = list_skills()

    assert "research" in skills
    assert "coding" in skills
    assert "general" in skills


def test_register_skill():
    skill = register_skill(
        skill_name="testing_demo",
        name="Testing Specialist",
        description="Tests software.",
        instructions="You are a testing specialist.",
        allowed_tools=["calculator"]
    )

    assert skill["name"] == "Testing Specialist"