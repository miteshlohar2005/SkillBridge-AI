import pymupdf as fitz

from app.cli import provision_admin
from app.services import resume_service


def _build_pdf_bytes(text: str) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), text)
    data = doc.tobytes()
    doc.close()
    return data


def _student_token(client, email: str) -> str:
    client.post(
        "/api/v1/auth/register",
        json={"full_name": "Student", "email": email, "password": "Password@123"},
    )
    return client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "Password@123"},
    ).json()["access_token"]


def test_valid_pdf_upload_analysis_and_ownership(client, isolated_env):
    t1 = _student_token(client, "owner@example.com")
    t2 = _student_token(client, "other@example.com")

    pdf_bytes = _build_pdf_bytes(
        "Mitesh Lohar\nBackend Engineer skilled in Python, FastAPI, PostgreSQL, C++, and TypeScript."
    )
    upload = client.post(
        "/api/v1/resumes/upload",
        files={"file": ("../../evil/my_resume.pdf", pdf_bytes, "application/pdf")},
        headers={"Authorization": f"Bearer {t1}"},
    )
    assert upload.status_code == 201, upload.text
    body = upload.json()
    assert body["status"] == "processed"
    assert body["original_filename"] == "my_resume.pdf"
    assert "file_path" not in body

    # Stored file must exist strictly inside storage_dir with safe UUID filename
    stored_files = list(isolated_env["storage_dir"].iterdir())
    assert len(stored_files) == 1
    assert stored_files[0].suffix == ".pdf"
    assert "evil" not in stored_files[0].name

    resume_id = body["id"]

    # Unified 55-skill taxonomy detects C++ and TypeScript too
    analysis = client.get(
        f"/api/v1/resumes/{resume_id}/analysis",
        headers={"Authorization": f"Bearer {t1}"},
    )
    assert analysis.status_code == 200
    assert {"Python", "FastAPI", "PostgreSQL", "C++", "TypeScript"} <= set(
        analysis.json()["skills"]
    )

    # Another user cannot read, analyze, or delete this resume
    assert (
        client.get(
            f"/api/v1/resumes/{resume_id}",
            headers={"Authorization": f"Bearer {t2}"},
        ).status_code
        == 404
    )
    assert (
        client.get(
            f"/api/v1/resumes/{resume_id}/analysis",
            headers={"Authorization": f"Bearer {t2}"},
        ).status_code
        == 404
    )
    assert (
        client.delete(
            f"/api/v1/resumes/{resume_id}",
            headers={"Authorization": f"Bearer {t2}"},
        ).status_code
        == 404
    )

    # Owner can delete cleanly
    assert (
        client.delete(
            f"/api/v1/resumes/{resume_id}",
            headers={"Authorization": f"Bearer {t1}"},
        ).status_code
        == 204
    )
    assert list(isolated_env["storage_dir"].iterdir()) == []


def test_rejects_spoofed_content_type_and_bad_extensions(client):
    token = _student_token(client, "badfiles@example.com")

    # Wrong extension even with valid PDF bytes and spoofed Content-Type
    valid_pdf = _build_pdf_bytes("Python Developer")
    resp_ext = client.post(
        "/api/v1/resumes/upload",
        files={"file": ("malware.exe", valid_pdf, "application/pdf")},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp_ext.status_code == 400

    # .pdf extension + spoofed Content-Type, but HTML/script payload (no %PDF- header)
    resp_sig = client.post(
        "/api/v1/resumes/upload",
        files={"file": ("fake.pdf", b"<html><script>alert(1)</script></html>", "application/pdf")},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp_sig.status_code == 400

    # %PDF- header followed by corrupted body
    resp_corrupt = client.post(
        "/api/v1/resumes/upload",
        files={"file": ("corrupt.pdf", b"%PDF-1.7\nnot-a-valid-xref", "application/pdf")},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp_corrupt.status_code == 400


def test_rejects_oversized_pdf_upload(client, monkeypatch):
    token = _student_token(client, "big@example.com")
    monkeypatch.setattr(resume_service, "MAX_RESUME_UPLOAD_BYTES", 500)

    big_pdf = _build_pdf_bytes("Python " * 500)
    assert len(big_pdf) > 500

    resp = client.post(
        "/api/v1/resumes/upload",
        files={"file": ("big.pdf", big_pdf, "application/pdf")},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 413


def test_company_cannot_upload_resume(client, db_session):
    provision_admin(db_session, "Admin", "adm_up@test.com", "AdminPass!1234")
    admin_token = client.post(
        "/api/v1/auth/login",
        json={"email": "adm_up@test.com", "password": "AdminPass!1234"},
    ).json()["access_token"]
    cid = client.post(
        "/api/v1/auth/register",
        json={"full_name": "Co", "email": "co_up@test.com", "password": "Password@123", "role": "company"},
    ).json()["id"]
    client.post(f"/api/v1/admin/users/{cid}/approve", headers={"Authorization": f"Bearer {admin_token}"})
    co_token = client.post(
        "/api/v1/auth/login",
        json={"email": "co_up@test.com", "password": "Password@123"},
    ).json()["access_token"]

    resp = client.post(
        "/api/v1/resumes/upload",
        files={"file": ("cv.pdf", _build_pdf_bytes("Python"), "application/pdf")},
        headers={"Authorization": f"Bearer {co_token}"},
    )
    assert resp.status_code == 403
