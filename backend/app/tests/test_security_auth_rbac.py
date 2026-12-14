from datetime import timedelta

import pytest

from app.cli import provision_admin
from app.core import config
from app.utils import rate_limit, security


def _register_and_login_student(client, email: str) -> tuple[str, dict]:
    reg = client.post(
        "/api/v1/auth/register",
        json={"full_name": "Student User", "email": email, "password": "Password@123"},
    )
    assert reg.status_code == 201, reg.text
    login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "Password@123"},
    )
    assert login.status_code == 200, login.text
    return login.json()["access_token"], reg.json()


def test_jwt_secret_rejects_insecure_defaults(monkeypatch):
    for bad in ("", "dev-secret-key", "change-me-to-a-long-random-string", "too-short"):
        monkeypatch.setenv("JWT_SECRET", bad)
        monkeypatch.setattr(config, "JWT_SECRET", bad)
        with pytest.raises(RuntimeError):
            config.get_jwt_secret()


def test_jwt_expiration_uses_configured_minutes_and_rejects_invalid(monkeypatch):
    monkeypatch.setattr(security, "ACCESS_TOKEN_EXPIRE_MINUTES", 15)
    token = security.create_access_token(user_id=42, role="student")
    payload = security.decode_access_token(token)
    assert payload["sub"] == "42"
    assert payload["role"] == "student"
    assert payload["type"] == "access"
    assert payload["exp"] - payload["iat"] == 15 * 60

    expired = security.create_access_token(
        user_id=42,
        role="student",
        expires_delta=timedelta(seconds=-10),
    )
    with pytest.raises(ValueError):
        security.decode_access_token(expired)

    with pytest.raises(ValueError):
        security.decode_access_token(token + "tamper")


def test_cannot_self_register_admin(client):
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Rogue Admin",
            "email": "rogue@example.com",
            "password": "Password@123",
            "role": "admin",
        },
    )
    assert resp.status_code == 403


def test_company_and_college_require_admin_approval(client, db_session):
    company_reg = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Acme Hiring",
            "email": "hr@acme.example.com",
            "password": "Password@123",
            "role": "company",
        },
    )
    assert company_reg.status_code == 201
    company_user = company_reg.json()
    assert company_user["role"] == "company"
    assert company_user["approval_status"] == "pending"
    assert company_user["is_active"] is False

    # Pending account cannot log in before approval
    pending_login = client.post(
        "/api/v1/auth/login",
        json={"email": "hr@acme.example.com", "password": "Password@123"},
    )
    assert pending_login.status_code == 403

    # Student cannot access admin approval endpoints
    student_token, _ = _register_and_login_student(client, "stud1@example.com")
    forbidden = client.get(
        "/api/v1/admin/users/pending",
        headers={"Authorization": f"Bearer {student_token}"},
    )
    assert forbidden.status_code == 403

    # Provision admin securely via server-side CLI helper and approve company
    provision_admin(db_session, "Platform Admin", "admin@example.com", "AdminPass!1234")
    admin_login = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "AdminPass!1234"},
    )
    assert admin_login.status_code == 200
    admin_token = admin_login.json()["access_token"]

    pending_list = client.get(
        "/api/v1/admin/users/pending",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert pending_list.status_code == 200
    assert any(u["id"] == company_user["id"] for u in pending_list.json())

    approve_resp = client.post(
        f"/api/v1/admin/users/{company_user['id']}/approve",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert approve_resp.status_code == 200
    assert approve_resp.json()["approval_status"] == "approved"
    assert approve_resp.json()["is_active"] is True

    # Approved company can now log in
    ok_login = client.post(
        "/api/v1/auth/login",
        json={"email": "hr@acme.example.com", "password": "Password@123"},
    )
    assert ok_login.status_code == 200


def test_job_endpoints_require_auth_and_company_or_admin_rbac(client, db_session):
    job_payload = {
        "title": "Backend Engineer",
        "company": "Acme Corp",
        "description": "Build production FastAPI and PostgreSQL APIs.",
    }

    # Unauthenticated POST and GET are blocked
    unauth_post = client.post("/api/v1/jobs/", json=job_payload)
    assert unauth_post.status_code in {401, 403}
    unauth_get = client.get("/api/v1/jobs/")
    assert unauth_get.status_code in {401, 403}

    # Student cannot create jobs
    student_token, _ = _register_and_login_student(client, "stud_jobs@example.com")
    student_post = client.post(
        "/api/v1/jobs/",
        json=job_payload,
        headers={"Authorization": f"Bearer {student_token}"},
    )
    assert student_post.status_code == 403

    # Admin + two companies
    provision_admin(db_session, "Admin", "admin_jobs@test.com", "AdminPass!1234")
    admin_token = client.post(
        "/api/v1/auth/login",
        json={"email": "admin_jobs@test.com", "password": "AdminPass!1234"},
    ).json()["access_token"]

    c1_id = client.post(
        "/api/v1/auth/register",
        json={"full_name": "C1", "email": "c1@test.com", "password": "Password@123", "role": "company"},
    ).json()["id"]
    c2_id = client.post(
        "/api/v1/auth/register",
        json={"full_name": "C2", "email": "c2@test.com", "password": "Password@123", "role": "company"},
    ).json()["id"]
    client.post(f"/api/v1/admin/users/{c1_id}/approve", headers={"Authorization": f"Bearer {admin_token}"})
    client.post(f"/api/v1/admin/users/{c2_id}/approve", headers={"Authorization": f"Bearer {admin_token}"})

    c1_token = client.post(
        "/api/v1/auth/login",
        json={"email": "c1@test.com", "password": "Password@123"},
    ).json()["access_token"]
    c2_token = client.post(
        "/api/v1/auth/login",
        json={"email": "c2@test.com", "password": "Password@123"},
    ).json()["access_token"]

    # Company 1 creates a job
    created = client.post(
        "/api/v1/jobs/",
        json=job_payload,
        headers={"Authorization": f"Bearer {c1_token}"},
    )
    assert created.status_code == 201
    job_id = created.json()["id"]
    assert created.json()["created_by"] == c1_id

    # Company 2 cannot modify or delete Company 1's job
    assert (
        client.put(
            f"/api/v1/jobs/{job_id}",
            json={"title": "Hijacked"},
            headers={"Authorization": f"Bearer {c2_token}"},
        ).status_code
        == 403
    )
    assert (
        client.delete(
            f"/api/v1/jobs/{job_id}",
            headers={"Authorization": f"Bearer {c2_token}"},
        ).status_code
        == 403
    )

    # Company 1 can update its own job, student can view
    assert (
        client.put(
            f"/api/v1/jobs/{job_id}",
            json={"title": "Senior Backend Engineer"},
            headers={"Authorization": f"Bearer {c1_token}"},
        ).status_code
        == 200
    )
    assert (
        client.get(
            f"/api/v1/jobs/{job_id}",
            headers={"Authorization": f"Bearer {student_token}"},
        ).json()["title"]
        == "Senior Backend Engineer"
    )

    # Company cannot access student-only market/CV endpoints
    assert (
        client.get(
            "/api/v1/resumes/",
            headers={"Authorization": f"Bearer {c1_token}"},
        ).status_code
        == 403
    )


def test_auth_rate_limiting_enforced(client, monkeypatch):
    monkeypatch.setattr(rate_limit, "RATE_LIMIT_ENABLED", True)
    monkeypatch.setattr(rate_limit, "AUTH_RATE_LIMIT_MAX_ATTEMPTS", 3)
    monkeypatch.setattr(rate_limit, "AUTH_RATE_LIMIT_WINDOW_SECONDS", 60)
    rate_limit.auth_rate_limiter.reset()

    for _ in range(3):
        resp = client.post(
            "/api/v1/auth/login",
            json={"email": "nobody@example.com", "password": "WrongPassword1"},
        )
        assert resp.status_code == 401

    limited = client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@example.com", "password": "WrongPassword1"},
    )
    assert limited.status_code == 429
    assert "Retry-After" in limited.headers
