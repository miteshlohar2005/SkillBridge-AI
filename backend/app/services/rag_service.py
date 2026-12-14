import logging

from groq import Groq, GroqError, RateLimitError

from app.core.config import GROQ_API_KEY, GROQ_MODEL, RAG_TOP_K
from app.services.ai_service import AIConfigurationError, AIRateLimitError, AIServiceError
from app.services.vector_store import VectorStoreError, search_documents

logger = logging.getLogger(__name__)


def get_groq_client() -> Groq | None:
    if not GROQ_API_KEY:
        return None
    return Groq(api_key=GROQ_API_KEY)


def retrieve_career_context(
    query: str,
    n_results: int | None = None,
) -> list[str]:
    top_k = n_results if n_results is not None else RAG_TOP_K
    try:
        result = search_documents(query, top_k)
    except VectorStoreError as exc:
        logger.warning("RAG retrieval unavailable, proceeding with empty context: %s", exc)
        return []

    documents = result.get("documents") or []
    if not documents:
        return []
    return list(documents[0] or [])


def generate_rag_answer(query: str) -> str:
    if not GROQ_API_KEY:
        raise AIConfigurationError("GROQ_API_KEY is not configured on the server.")

    context = retrieve_career_context(query)
    if not context:
        return "I could not find relevant career guidance in the knowledge base for that question."

    context_text = "\n\n".join(context)
    prompt = f"""
You are an AI career advisor.

Use the provided career knowledge to answer
the user's question.

Career knowledge:
{context_text}

User question:
{query}

Give practical and concise career guidance.
Do not invent information that is not supported
by the provided career knowledge.
"""

    try:
        client = Groq(api_key=GROQ_API_KEY)
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": "You are a professional AI career advisor."},
                {"role": "user", "content": prompt},
            ],
        )
    except RateLimitError as exc:
        logger.warning("Groq rate limit hit in RAG answer: %s", exc)
        raise AIRateLimitError(
            "The AI service is temporarily rate-limited. Please try again in a minute."
        ) from exc
    except GroqError as exc:
        logger.error("Groq API error in RAG answer: %s", exc)
        raise AIServiceError("RAG response generation failed due to an upstream error.") from exc

    content = response.choices[0].message.content if response.choices else None
    if not content or not content.strip():
        raise AIServiceError("AI returned an empty response.")
    return content.strip()
