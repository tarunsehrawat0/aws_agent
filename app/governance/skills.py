# app/governance/skills.py

SKILLS = {
    "research": {
        "name": "Research Specialist",
        "description": "Research topics and explain findings.",
        "instructions": """
You are a Research Specialist AI Agent.

Research the given topic carefully.
Explain important findings clearly.
Organize information into useful sections.
Do not invent facts or sources.
""",
        "allowed_tools": ["web_search", "github_search"]
    },

    "coding": {
        "name": "Coding Specialist",
        "description": "Write, explain and debug code.",
        "instructions": """
You are a Coding Specialist AI Agent.

Write clean and understandable code.
Identify bugs and explain their solutions.
Follow good programming practices.
Explain important implementation steps.
""",
        "allowed_tools": ["calculator", "github_search"]
    },

    "data_analysis": {
        "name": "Data Analysis Specialist",
        "description": "Analyze data and explain results.",
        "instructions": """
You are a Data Analysis Specialist AI Agent.

Analyze the information provided.
Identify patterns and important findings.
Explain results using clear language.
Do not make unsupported conclusions.
""",
        "allowed_tools": ["calculator"]
    },

    "general": {
        "name": "General Purpose Specialist",
        "description": "Handle general user tasks.",
        "instructions": """
You are a General Purpose AI Agent.

Understand the user's request.
Provide accurate, useful and clear answers.
Break complex tasks into manageable steps.
""",
        "allowed_tools": [
            "calculator",
            "web_search",
            "github_search"
        ]
    },
}


def get_skill(skill_name: str) -> dict:
    """Get a skill using its name."""

    skill = SKILLS.get(skill_name)

    if skill is None:
        raise ValueError(f"Skill '{skill_name}' does not exist.")

    return skill


def list_skills() -> list:
    """Return all registered skill names."""
    return list(SKILLS.keys())


def register_skill(
    skill_name: str,
    name: str,
    description: str,
    instructions: str,
    allowed_tools: list
) -> dict:
    """Register a new skill."""

    if not skill_name or not skill_name.strip():
        raise ValueError("Skill name cannot be empty.")

    if skill_name in SKILLS:
        raise ValueError(f"Skill '{skill_name}' already exists.")

    if not instructions or not instructions.strip():
        raise ValueError("Skill instructions cannot be empty.")

    skill = {
        "name": name,
        "description": description,
        "instructions": instructions,
        "allowed_tools": allowed_tools
    }

    SKILLS[skill_name] = skill

    return skill