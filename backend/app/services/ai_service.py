import logging

from groq import Groq, GroqError, RateLimitError

from app.core.config import GROQ_API_KEY, GROQ_MODEL
from app.services.career_analysis import analyze_career_fit

logger = logging.getLogger(__name__)


class AIServiceError(RuntimeError):
    """Base error for upstream LLM service failures."""


class AIConfigurationError(AIServiceError):
    """Raised when required LLM credentials are missing."""


class AIRateLimitError(AIServiceError):
    """Raised when the LLM provider rejects a request due to rate limiting."""


def build_career_prompt(resume_skills: list[str], job_skills: list[str]) -> str:
    analysis = analyze_career_fit(resume_skills, job_skills)

    prompt = f"""
You are an AI career advisor.

Analyze the candidate against the target job.

Candidate skills:
{", ".join(resume_skills)}

Required job skills:
{", ".join(job_skills)}

Match score:
{analysis["match_score"]}%

Matched skills:
{", ".join(analysis["matched_skills"])}

Missing skills:
{", ".join(analysis["missing_skills"])}

Provide:
1. Overall fit assessment
2. Most important skill gaps
3. Recommended learning priorities
4. Practical next steps
"""
    return prompt.strip()


def generate_career_advice(resume_skills: list[str], job_skills: list[str]) -> str:
    """Generate AI career advice using Groq; fails explicitly when unconfigured."""
    if not GROQ_API_KEY:
        raise AIConfigurationError("GROQ_API_KEY is not configured on the server.")

    try:
        client = Groq(api_key=GROQ_API_KEY)
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": "You are a helpful AI career coach."},
                {"role": "user", "content": build_career_prompt(resume_skills, job_skills)},
            ],
            temperature=0.7,
            max_tokens=500,
        )
    except RateLimitError as exc:
        logger.warning("Groq rate limit hit in career advice: %s", exc)
        raise AIRateLimitError(
            "The AI service is temporarily rate-limited. Please try again in a minute."
        ) from exc
    except GroqError as exc:
        logger.error("Groq API error in career advice: %s", exc)
        raise AIServiceError("AI career advice generation failed due to an upstream error.") from exc
    except Exception as exc:
        logger.error("Unexpected error in career advice: %s", exc)
        raise AIServiceError("AI career advice generation failed.") from exc

    answer = response.choices[0].message.content if response.choices else None
    if not answer or not answer.strip():
        raise AIServiceError("AI returned an empty career advice response.")
    return answer.strip()
