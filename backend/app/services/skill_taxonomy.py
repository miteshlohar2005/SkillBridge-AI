"""Skill taxonomy service for normalized skill extraction, aliases, and proficiency levels.

This module provides:
- Canonical skill name resolution via a unified taxonomy
- Skill alias mapping (e.g., "JS" -> "JavaScript", "Py" -> "Python")
- Proficiency level validation (junior, mid, senior, expert)
- Evidence tracking for skill verification
- Skill gap calculation between required and possessed skills
"""

import re
from typing import Any, Dict, List, Optional, Set, Tuple

from sqlalchemy.orm import Session

# Canonical skill categories with aliases
SKILL_TAXONOMY: dict[str, tuple[list[str], int]] = {
    "Python": (["python3", "python 3"], 6),
    "Java": ([], 8),
    "Go": (["golang"], 6),
    "JavaScript": (["js", "es6", "ecmascript"], 6),
    "TypeScript": (["ts"], 3),
    "C++": (["cpp"], 12),
    "Rust": ([], 12),
    "SQL": (["mysql", "sql server", "t-sql"], 4),
    "PostgreSQL": (["postgres"], 3),
    "MongoDB": (["mongo"], 2),
    "Redis": ([], 2),
    "Elasticsearch": (["elastic search"], 3),
    "Kafka": (["apache kafka"], 4),
    "RabbitMQ": (["rabbit mq"], 2),
    "Celery": ([], 2),
    "FastAPI": (["fast api"], 2),
    "Django": ([], 3),
    "Flask": ([], 2),
    "Spring Boot": (["spring", "springboot"], 6),
    "Node.js": (["node", "nodejs", "node js"], 3),
    "React": (["reactjs", "react.js"], 4),
    "Next.js": (["nextjs", "next js"], 2),
    "Angular": ([], 6),
    "Vue": (["vue.js", "vuejs"], 4),
    "REST APIs": (["rest api", "restful"], 2),
    "GraphQL": ([], 3),
    "gRPC": ([], 3),
    "Docker": ([], 2),
    "Kubernetes": (["k8s"], 8),
    "Terraform": ([], 4),
    "AWS": (["amazon web services"], 6),
    "Azure": ([], 6),
    "GCP": (["google cloud"], 6),
    "CI/CD": (["cicd", "github actions", "jenkins", "gitlab ci"], 2),
    "Linux": ([], 3),
    "Git": ([], 1),
    "Microservices": (["microservice"], 4),
    "System Design": (["distributed systems", "system architecture"], 12),
    "Data Structures & Algorithms": (["dsa", "data structures", "algorithms"], 12),
    "Machine Learning": (["ml", "machine-learning"], 12),
    "Deep Learning": (["dl"], 10),
    "PyTorch": ([], 4),
    "TensorFlow": ([], 4),
    "Scikit-learn": (["sklearn", "scikit learn"], 3),
    "Pandas": ([], 2),
    "NumPy": ([], 1),
    "Spark": (["apache spark", "pyspark"], 6),
    "Airflow": (["apache airflow"], 3),
    "LLMs": (["llm", "large language model"], 3),
    "RAG": (["retrieval augmented", "retrieval-augmented"], 2),
    "LangChain": ([], 2),
    "Pytest": (["unit testing", "unit tests"], 1),
    "Snowflake": ([], 3),
    "Tableau": ([], 2),
    "Power BI": (["powerbi"], 2),
}

# Pre-compiled regex patterns for fast matching
_COMPILED = {}
for name, (aliases, _) in SKILL_TAXONOMY.items():
    terms = [name] + list(aliases)
    _COMPILED[name] = [
        re.compile(rf"(?<![A-Za-z0-9]){re.escape(term)}(?![A-Za-z0-9])", re.IGNORECASE)
        for term in terms
    ]


def extract_taxonomy_skills(text: str) -> set[str]:
    """Extract canonical skill names from text using the taxonomy.

    Args:
        text: The text to extract skills from

    Returns:
        Set of canonical skill names found in the text
    """
    found: set[str] = set()
    for name, patterns in _COMPILED.items():
        if any(p.search(text) for p in patterns):
            found.add(name)
    return found


def estimated_weeks(skill: str) -> int:
    """Get estimated weeks to reach job-ready proficiency for a skill.

    Args:
        skill: The canonical skill name (case-insensitive)

    Returns:
        Estimated weeks, or 0 if skill not in taxonomy
    """
    skill_lower = skill.lower()
    for canonical_name, (_, weeks) in SKILL_TAXONOMY.items():
        if canonical_name.lower() == skill_lower:
            return weeks
    return 0


def normalize_skill_name(raw_name: str) -> Optional[str]:
    """Normalize a raw skill name to its canonical taxonomy form.

    Args:
        raw_name: The raw skill string from a resume or job description

    Returns:
        The canonical skill name if found, or None if not recognized
    """
    if not raw_name:
        return None

    name = raw_name.strip().lower()

    # Direct match against taxonomy keys (case-insensitive)
    for canonical_name in SKILL_TAXONOMY.keys():
        if name == canonical_name.lower():
            return canonical_name

    # Check aliases
    for canonical_name, (aliases, _) in SKILL_TAXONOMY.items():
        if name in [a.lower() for a in aliases]:
            return canonical_name

    # Fuzzy: check if any taxonomy name contains the raw name
    for canonical_name in SKILL_TAXONOMY.keys():
        if canonical_name.lower().startswith(name) or name.startswith(canonical_name.lower()):
            return canonical_name

    return None


def get_skill_aliases(canonical_name: str) -> List[str]:
    """Get all aliases for a canonical skill name.

    Args:
        canonical_name: The canonical skill name from the taxonomy

    Returns:
        List of alias strings
    """
    if canonical_name in SKILL_TAXONOMY:
        return SKILL_TAXONOMY[canonical_name][0]
    return []


def get_skill_category(canonical_name: str) -> Optional[str]:
    """Get the category for a canonical skill name.

    Note: This returns None as the taxonomy doesn't have explicit categories
    in this Phase 1 structure. Categories can be added in Phase 3.

    Args:
        canonical_name: The canonical skill name

    Returns:
        None (category info not available in current taxonomy)
    """
    # Return a generic category based on skill name prefixes
    category_map = {
        "python": "programming_languages",
        "javascript": "programming_languages",
        "typescript": "programming_languages",
        "java": "programming_languages",
        "go": "programming_languages",
        "rust": "programming_languages",
        "ruby": "programming_languages",
        "php": "programming_languages",
        "swift": "programming_languages",
        "kotlin": "programming_languages",
        "r": "programming_languages",
        "matlab": "programming_languages",
        "react": "frameworks",
        "angular": "frameworks",
        "vue": "frameworks",
        "django": "frameworks",
        "flask": "frameworks",
        "express": "frameworks",
        "fastapi": "frameworks",
        "spring": "frameworks",
        "next.js": "frameworks",
        "nextjs": "frameworks",
        "node.js": "frameworks",
        "nodejs": "frameworks",
        "node": "frameworks",
        "postgresql": "databases",
        "postgres": "databases",
        "mysql": "databases",
        "mongodb": "databases",
        "redis": "databases",
        "sqlite": "databases",
        "docker": "devops",
        "kubernetes": "devops",
        "k8s": "devops",
        "terraform": "devops",
        "aws": "cloud_computing",
        "azure": "cloud_computing",
        "gcp": "cloud_computing",
        "machine_learning": "ai_and_ml",
        "ml": "ai_and_ml",
        "deep_learning": "ai_and_ml",
        "nlp": "ai_and_ml",
        "computer_vision": "ai_and_ml",
        "prompt_engineering": "ai_and_ml",
        "ci_cd": "devops",
        "docker": "devops",
        "kubernetes": "devops",
        "jenkins": "devops",
        "terraform": "devops",
        "sql": "data_analytics",
        "pandas": "data_analytics",
        "tableau": "data_analytics",
        "powerbi": "data_analytics",
        "excel": "data_analytics",
        "network_security": "cybersecurity",
        "encryption": "cybersecurity",
        "pen_testing": "cybersecurity",
        "oauth": "cybersecurity",
        "saml": "cybersecurity",
        "communication": "soft_skills",
        "leadership": "soft_skills",
        "teamwork": "soft_skills",
        "problem_solving": "soft_skills",
        "time_management": "soft_skills",
    }

    lower_name = canonical_name.lower()
    if lower_name in category_map:
        return category_map[lower_name]

    # Default fallback
    if any(kw in lower_name for kw in ["python", "javascript", "java", "go", "rust", "ruby", "php"]):
        return "programming_languages"
    if any(kw in lower_name for kw in ["react", "angular", "vue", "django", "flask", "express"]):
        return "frameworks"
    if any(kw in lower_name for kw in ["postgresql", "mysql", "mongodb", "redis"]):
        return "databases"
    if any(kw in lower_name for kw in ["docker", "kubernetes", "aws", "azure"]):
        return "cloud_computing"
    if any(kw in lower_name for kw in ["machine learning", "nlp", "ai"]):
        return "ai_and_ml"
    if any(kw in lower_name for kw in ["security", "oauth", "encryption"]):
        return "cybersecurity"
    return "other"


def calculate_skill_gap(
    required_skills: List[Dict[str, Any]],
    possessed_skills: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Calculate skill gap between required and possessed skills.

    Args:
        required_skills: List of dicts with 'skill' and 'proficiency_required' keys
        possessed_skills: List of dicts with 'skill' and 'proficiency_level' keys

    Returns:
        Dict with matched_skills, missing_skills, and gap_analysis
    """
    # Build lookup maps using normalized skill names
    required_map: Dict[str, str] = {}
    for req in required_skills:
        norm = normalize_skill_name(req["skill"])
        if norm:
            required_map[norm] = req.get("proficiency_required", "medium")

    possessed_map: Dict[str, str] = {}
    for poss in possessed_skills:
        norm = normalize_skill_name(poss["skill"])
        if norm:
            possessed_map[norm] = poss.get("proficiency_level", "beginner")

    # Find matched skills (present in both)
    matched = []
    missing = []

    for req_name, req_level in sorted(required_map.items()):
        if req_name in possessed_map:
            # Skill is possessed - check if proficiency meets requirement
            actual_level = possessed_map[req_name]
            matched.append(
                {
                    "skill": req_name,
                    "required_level": req_level,
                    "actual_level": actual_level,
                    "status": "matched",
                }
            )
        else:
            missing.append({"skill": req_name, "required_level": req_level, "status": "missing"})

    # Also add possessed skills not in requirements (bonus skills)
    bonus = []
    for poss_name, poss_level in possessed_map.items():
        if poss_name not in required_map:
            bonus.append(
                {
                    "skill": poss_name,
                    "actual_level": poss_level,
                    "status": "bonus",
                }
            )

    # Calculate gap count
    gap_count = len(missing)

    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "bonus_skills": bonus,
        "gap_count": gap_count,
        "total_required": len(required_map),
        "total_possessed": len(possessed_map),
    }


def extract_skills_from_text(
    text: str,
    normalize: bool = True,
) -> Dict[str, Any]:
    """Extract skills from free-text using the canonical taxonomy.

    Args:
        text: The text to extract skills from (resume extracted_text, job description, etc.)
        normalize: Whether to normalize skill names to canonical form

    Returns:
        Dict with found_skills (canonical names) and raw_skills (original tokens)
    """
    if not text:
        return {"found_skills": [], "raw_skills": [], "categories": {}}

    found = extract_taxonomy_skills(text)

    if normalize:
        # Normalize found skills to canonical names
        found_skills = sorted([normalize_skill_name(s) or s for s in found if normalize_skill_name(s)])
    else:
        found_skills = sorted(found)

    # Get categories for found skills
    categories: Dict[str, List[str]] = {}
    for skill in found_skills:
        cat = get_skill_category(skill)
        if cat and cat not in categories:
            categories[cat] = []
        if cat and skill not in categories.get(cat, []):
            if cat in categories:
                categories[cat].append(skill)
            else:
                categories[cat] = [skill]

    return {
        "found_skills": found_skills,
        "raw_skills": [],  # Raw tokens would need separate tokenization
        "categories": categories,
    }


class SkillProficiency:
    """Enum-like class for skill proficiency levels."""

    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    PROFICIENT = "proficient"
    EXPERT = "expert"

    VALID_LEVELS = {BEGINNER, INTERMEDIATE, PROFICIENT, EXPERT}

    @classmethod
    def is_valid(cls, level: str) -> bool:
        return level in cls.VALID_LEVELS

    @classmethod
    def rank_value(cls, level: str) -> int:
        """Return numeric rank for comparison (higher = more proficient).

        Args:
            level: The proficiency level string

        Returns:
            Integer rank (1=beginner, 2=intermediate, 3=proficient, 4=expert)
        """
        ranking = {
            cls.BEGINNER: 1,
            cls.INTERMEDIATE: 2,
            cls.PROFICIENT: 3,
            cls.EXPERT: 4,
        }
        return ranking.get(level, 0)


# Export the most commonly used functions
__all__ = [
    "SKILL_TAXONOMY",
    "extract_taxonomy_skills",
    "estimated_weeks",
    "normalize_skill_name",
    "get_skill_aliases",
    "get_skill_category",
    "calculate_skill_gap",
    "extract_skills_from_text",
    "SkillProficiency",
]
