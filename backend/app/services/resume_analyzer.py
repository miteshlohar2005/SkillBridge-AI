from app.services.skill_normalizer import normalize_skills
from app.services.skill_taxonomy import extract_taxonomy_skills


def extract_basic_info(text: str) -> dict:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    skills = normalize_skills(extract_skills(text))

    return {
        "name": lines[0] if lines else None,
        "skills": skills,
    }


def extract_skills(text: str) -> list[str]:
    """Extract canonical skills using the unified 55-skill taxonomy."""
    return sorted(extract_taxonomy_skills(text))
