import uuid

from app.utils.security import hash_password, verify_password


def test_register_user_success(client):
    email = f"user{uuid.uuid4().hex[:8]}@example.com"
    payload = {
        "full_name": "Akshay Mohan",
        "email": email,
        "password": "Password@123",
    }

    response = client.post("/api/v1/auth/register", json=payload)

    assert response.status_code == 201, response.text
    data = response.json()
    assert data["full_name"] == payload["full_name"]
    assert data["email"] == payload["email"]
    assert data["role"] == "student"
    assert data["approval_status"] == "approved"
    assert "password" not in data


def test_long_password_hash_and_verify():
    long_password = "a" * 200
    distinct_long_password = ("a" * 199) + "b"
    hashed = hash_password(long_password)

    assert isinstance(hashed, str)
    assert verify_password(long_password, hashed) is True
    assert verify_password(distinct_long_password, hashed) is False


def test_register_user_allows_long_passwords_and_login(client):
    email = f"user{uuid.uuid4().hex[:8]}@example.com"
    long_password = "a" * 200
    payload = {
        "full_name": "Long Password User",
        "email": email,
        "password": long_password,
    }

    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201, response.text

    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": long_password},
    )
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]

    me_resp = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == email


def test_register_rejects_short_password_and_duplicate_email(client):
    email = f"dup{uuid.uuid4().hex[:8]}@example.com"

    short_resp = client.post(
        "/api/v1/auth/register",
        json={"full_name": "Short Pass", "email": email, "password": "123"},
    )
    assert short_resp.status_code == 422

    ok_resp = client.post(
        "/api/v1/auth/register",
        json={"full_name": "First User", "email": email, "password": "Password@123"},
    )
    assert ok_resp.status_code == 201

    dup_resp = client.post(
        "/api/v1/auth/register",
        json={"full_name": "Second User", "email": email, "password": "Password@123"},
    )
    assert dup_resp.status_code == 400
