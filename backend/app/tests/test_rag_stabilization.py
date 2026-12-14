import pytest

from app.cli import provision_admin
from app.services import ai_service, career_assistant, career_knowledge, rag_service, vector_store


def test_career_knowledge_skips_duplicate_ingestion(monkeypatch):
    upserted = []

    monkeypatch.setattr(
        career_knowledge,
        "get_existing_ids",
        lambda ids: {"docker_1", "fastapi_1"},
    )
    monkeypatch.setattr(
        career_knowledge,
        "add_document",
        lambda document_id, text, metadata=None: upserted.append(document_id),
    )

    inserted = career_knowledge.load_career_knowledge()
    assert inserted == len(career_knowledge.CAREER_KNOWLEDGE) - 2
    assert "docker_1" not in upserted
    assert "fastapi_1" not in upserted
    assert {"python_1", "machine_learning_1", "sql_1"} == set(upserted)


def test_rag_and_assistant_do_not_fake_ai_when_key_missing(monkeypatch):
    monkeypatch.setattr(rag_service, "GROQ_API_KEY", None)
    monkeypatch.setattr(career_assistant, "GROQ_API_KEY", None)

    with pytest.raises(ai_service.AIConfigurationError):
        rag_service.generate_rag_answer("How do I learn Docker?")

    with pytest.raises(ai_service.AIConfigurationError):
        career_assistant.generate_career_assistant_response(
            "What skill should I prioritize?",
            ["Python"],
            ["Python", "Docker"],
        )


def test_retrieve_career_context_handles_vector_store_failure(monkeypatch):
    def _boom(*args, **kwargs):
        raise vector_store.VectorStoreError("Chroma offline")

    monkeypatch.setattr(rag_service, "search_documents", _boom)
    assert rag_service.retrieve_career_context("docker") == []


def test_assistant_endpoint_uses_json_body_and_handles_missing_key(
    client, db_session, monkeypatch
):
    monkeypatch.setattr(career_assistant, "GROQ_API_KEY", None)
    monkeypatch.setattr(
        rag_service,
        "retrieve_career_context",
        lambda *args, **kwargs: ["Docker guidance"],
    )

    # Create admin + company to publish job, and student with resume
    provision_admin(db_session, "Admin", "adm_rag@test.com", "AdminPass!1234")
    admin_token = client.post(
        "/api/v1/auth/login",
        json={"email": "adm_rag@test.com", "password": "AdminPass!1234"},
    ).json()["access_token"]

    job_id = client.post(
        "/api/v1/jobs/",
        json={
            "title": "Backend Engineer",
            "company": "Acme",
            "description": "Need Python and Docker experience.",
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    ).json()["id"]

    client.post(
        "/api/v1/auth/register",
        json={"full_name": "Stud", "email": "stud_rag@test.com", "password": "Password@123"},
    )
    stud_token = client.post(
        "/api/v1/auth/login",
        json={"email": "stud_rag@test.com", "password": "Password@123"},
    ).json()["access_token"]

    import pymupdf as fitz

    doc = fitz.open()
    doc.new_page().insert_text((72, 72), "Python Developer")
    pdf_bytes = doc.tobytes()
    doc.close()

    resume_id = client.post(
        "/api/v1/resumes/upload",
        files={"file": ("cv.pdf", pdf_bytes, "application/pdf")},
        headers={"Authorization": f"Bearer {stud_token}"},
    ).json()["id"]

    # Missing GROQ_API_KEY returns 503 instead of fake AI or 500
    resp = client.post(
        f"/api/v1/jobs/{job_id}/assistant/{resume_id}",
        json={"question": "What should I learn next?"},
        headers={"Authorization": f"Bearer {stud_token}"},
    )
    assert resp.status_code == 503

    # Mock real response path
    monkeypatch.setattr(
        "app.api.v1.jobs.generate_career_assistant_response",
        lambda q, r, j: f"Prioritize Docker for: {q}",
    )
    ok_resp = client.post(
        f"/api/v1/jobs/{job_id}/assistant/{resume_id}",
        json={"question": "What should I learn next?"},
        headers={"Authorization": f"Bearer {stud_token}"},
    )
    assert ok_resp.status_code == 200
    assert ok_resp.json()["answer"] == "Prioritize Docker for: What should I learn next?"
