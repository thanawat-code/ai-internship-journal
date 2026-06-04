"""Lightweight keyword/skill dictionary shared by the stub AI provider.

This is intentionally simple and deterministic. Real skill extraction is
handled by the LLM-backed providers in later phases.
"""

# Maps a lowercase keyword found in text to a canonical skill/tag label.
KEYWORD_TO_SKILL: dict[str, str] = {
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "k8s": "Kubernetes",
    "linux": "Linux",
    "python": "Python",
    "fastapi": "FastAPI",
    "react": "React",
    "next.js": "Next.js",
    "nextjs": "Next.js",
    "typescript": "TypeScript",
    "javascript": "JavaScript",
    "sql": "SQL",
    "postgres": "PostgreSQL",
    "postgresql": "PostgreSQL",
    "redis": "Redis",
    "networking": "Networking",
    "network": "Networking",
    "vlan": "VLAN",
    "cisco": "Cisco",
    "switch": "Switching",
    "router": "Routing",
    "firewall": "Firewall",
    "security": "Security",
    "git": "Git",
    "ci/cd": "CI/CD",
    "cicd": "CI/CD",
    "pipeline": "CI/CD",
    "nginx": "Nginx",
    "api": "API Development",
    "documentation": "Documentation",
    "testing": "Testing",
    "test": "Testing",
}


def extract_skills(text: str, limit: int = 8) -> list[str]:
    """Return canonical skills detected in *text*, preserving first-seen order."""
    lowered = text.lower()
    seen: list[str] = []
    for keyword, skill in KEYWORD_TO_SKILL.items():
        if keyword in lowered and skill not in seen:
            seen.append(skill)
    return seen[:limit]
