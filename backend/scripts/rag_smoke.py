"""Manual RAG smoke check script (requires ChromaDB embedding cache and GROQ_API_KEY)."""

from app.services.career_knowledge import load_career_knowledge
from app.services.rag_service import generate_rag_answer


def main() -> None:
    load_career_knowledge()
    answer = generate_rag_answer("What should I learn to improve my Docker skills?")
    print(answer)


if __name__ == "__main__":
    main()
