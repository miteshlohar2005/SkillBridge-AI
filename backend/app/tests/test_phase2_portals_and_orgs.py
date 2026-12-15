"""Regression tests for Phase 2 organizations, RBAC portals, and tenant isolation."""

from datetime import datetime, timezone

from app.utils.security import create_access_token, hash_password
from app.models.job import Job
from app.models.organization import (
    CollegeCohort,
    Department,
    Organization,
)
from app.models.resume import Resume
from app.models.user import ApprovalStatus, User, UserRole


def _auth_header(user: User) -> dict[str, str]:
    token = create_access_token(user_id=user.id, role=user.role)
    return {"Authorization": f"Bearer {token}"}


def _create_user(
    db_session,
    *,
    email: str,
    full_name: str,
    role: UserRole,
    approval_status: ApprovalStatus = ApprovalStatus.APPROVED,
    organization_id: int | None = None,
    cohort_id: int | None = None,
) -> User:
    user = User(
        full_name=full_name,
        email=email,
        password=hash_password("StrongPass123!"),
        role=role.value,
        approval_status=approval_status.value,
        is_active=True,
        organization_id=organization_id,
        cohort_id=cohort_id,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def test_admin_portal_endpoints_and_rbac(client, db_session):
    admin = _create_user(
        db_session,
        email="admin@skillbridge.com",
        full_name="Platform Admin",
        role=UserRole.ADMIN,
    )
    student = _create_user(
        db_session,
        email="student@skillbridge.com",
        full_name="Student One",
        role=UserRole.STUDENT,
    )
    pending_company = _create_user(
        db_session,
        email="pending-co@skillbridge.com",
        full_name="Pending Recruiter",
        role=UserRole.COMPANY,
        approval_status=ApprovalStatus.PENDING,
    )

    org = Organization(
        name="Acme Corp",
        type="company",
        domain="acme.com",
        is_verified=False,
    )
    db_session.add(org)
    db_session.commit()
    db_session.refresh(org)

    # Non-admins must be rejected.
    for path in (
        "/api/v1/admin/statistics",
        "/api/v1/admin/organizations",
        "/api/v1/admin/users",
    ):
        resp = client.get(path, headers=_auth_header(student))
        assert resp.status_code == 403

    # Admin statistics reflect real DB records.
    stats_resp = client.get("/api/v1/admin/statistics", headers=_auth_header(admin))
    assert stats_resp.status_code == 200
    stats = stats_resp.json()
    assert stats["total_organizations"] == 1
    assert stats["total_companies"] == 1
    assert stats["pending_approvals"] == 1
    assert stats["total_users"] == 3

    # Users response never leaks secrets/password hashes.
    users_resp = client.get("/api/v1/admin/users", headers=_auth_header(admin))
    assert users_resp.status_code == 200
    users_payload = users_resp.json()
    assert len(users_payload) == 3
    for item in users_payload:
        assert "hashed_password" not in item
        assert "password" not in item

    # Organization verification updates state.
    verify_resp = client.post(
        f"/api/v1/admin/organizations/{org.id}/verify",
        headers=_auth_header(admin),
    )
    assert verify_resp.status_code == 200
    assert verify_resp.json()["is_verified"] is True

    # Ensure pending company user cannot call company endpoints before approval.
    company_resp = client.get("/api/v1/company/profile", headers=_auth_header(pending_company))
    assert company_resp.status_code == 403


def test_organization_endpoints_and_membership_isolation(client, db_session):
    admin = _create_user(
        db_session,
        email="org-admin@skillbridge.com",
        full_name="Org Admin",
        role=UserRole.ADMIN,
    )
    outsider = _create_user(
        db_session,
        email="outsider@skillbridge.com",
        full_name="Outsider Student",
        role=UserRole.STUDENT,
    )

    create_resp = client.post(
        "/api/v1/organizations/",
        json={"name": "Beta Labs", "type": "company", "domain": "beta.com"},
        headers=_auth_header(admin),
    )
    assert create_resp.status_code == 201
    org_id = create_resp.json()["id"]

    # Non-admin cannot create orgs.
    forbidden_create = client.post(
        "/api/v1/organizations/",
        json={"name": "Rogue Org", "type": "company"},
        headers=_auth_header(outsider),
    )
    assert forbidden_create.status_code == 403

    # Outsider cannot read non-member org.
    forbidden_get = client.get(f"/api/v1/organizations/{org_id}", headers=_auth_header(outsider))
    assert forbidden_get.status_code == 403


def test_college_portal_strict_tenant_isolation(client, db_session):
    college_a = Organization(
        name="Alpha Institute",
        type="college",
        domain="alpha.edu",
        is_verified=True,
    )
    college_b = Organization(
        name="Beta University",
        type="college",
        domain="beta.edu",
        is_verified=True,
    )
    db_session.add_all([college_a, college_b])
    db_session.commit()
    db_session.refresh(college_a)
    db_session.refresh(college_b)

    coord_a = _create_user(
        db_session,
        email="coord-a@alpha.edu",
        full_name="Coord Alpha",
        role=UserRole.COLLEGE,
        organization_id=college_a.id,
    )
    coord_b = _create_user(
        db_session,
        email="coord-b@beta.edu",
        full_name="Coord Beta",
        role=UserRole.COLLEGE,
        organization_id=college_b.id,
    )

    cohort_a = CollegeCohort(
        organization_id=college_a.id,
        name="CS 2026",
        department="Computer Science",
        graduation_year=2026,
    )
    dept_a = Department(
        organization_id=college_a.id,
        name="Computer Science",
        code="CS",
    )
    db_session.add_all([cohort_a, dept_a])
    db_session.commit()
    db_session.refresh(cohort_a)

    student_a = _create_user(
        db_session,
        email="alice@alpha.edu",
        full_name="Alice Alpha",
        role=UserRole.STUDENT,
        organization_id=college_a.id,
        cohort_id=cohort_a.id,
    )
    db_session.add(
        Resume(
            user_id=student_a.id,
            original_filename="alice.pdf",
            stored_filename="alice_safe.pdf",
            file_path="alice_safe.pdf",
            file_type="pdf",
            status="processed",
            extracted_text="Experienced in Python, FastAPI, SQL, and Docker.",
            created_at=datetime.now(timezone.utc),
        )
    )
    db_session.commit()

    # College A sees its own students, cohorts, and departments.
    assert client.get("/api/v1/college/profile", headers=_auth_header(coord_a)).json()["college_name"] == "Alpha Institute"
    assert len(client.get("/api/v1/college/cohorts", headers=_auth_header(coord_a)).json()) == 1
    assert len(client.get("/api/v1/college/departments", headers=_auth_header(coord_a)).json()) == 1
    students_a = client.get("/api/v1/college/students", headers=_auth_header(coord_a)).json()
    assert len(students_a) == 1
    assert students_a[0]["email"] == "alice@alpha.edu"

    # College B sees zero records from College A.
    assert client.get("/api/v1/college/profile", headers=_auth_header(coord_b)).json()["college_name"] == "Beta University"
    assert client.get("/api/v1/college/cohorts", headers=_auth_header(coord_b)).json() == []
    assert client.get("/api/v1/college/departments", headers=_auth_header(coord_b)).json() == []
    assert client.get("/api/v1/college/students", headers=_auth_header(coord_b)).json() == []

    # Students cannot access college portal endpoints.
    assert client.get("/api/v1/college/students", headers=_auth_header(student_a)).status_code == 403

    # College A can create a new cohort and department scoped to College A only.
    new_cohort = client.post(
        "/api/v1/college/cohorts",
        json={"name": "AI 2027", "department": "AI", "graduation_year": 2027},
        headers=_auth_header(coord_a),
    )
    assert new_cohort.status_code == 201
    assert new_cohort.json()["organization_id"] == college_a.id
    assert client.get("/api/v1/college/cohorts", headers=_auth_header(coord_b)).json() == []


def test_company_portal_isolation_and_job_ownership(client, db_session):
    company_a = Organization(name="Company A", type="company", is_verified=True)
    company_b = Organization(name="Company B", type="company", is_verified=True)
    db_session.add_all([company_a, company_b])
    db_session.commit()
    db_session.refresh(company_a)
    db_session.refresh(company_b)

    recruiter_a = _create_user(
        db_session,
        email="rec-a@companya.com",
        full_name="Recruiter A",
        role=UserRole.COMPANY,
        organization_id=company_a.id,
    )
    recruiter_b = _create_user(
        db_session,
        email="rec-b@companyb.com",
        full_name="Recruiter B",
        role=UserRole.COMPANY,
        organization_id=company_b.id,
    )
    student = _create_user(
        db_session,
        email="s@student.org",
        full_name="Student S",
        role=UserRole.STUDENT,
    )

    job_resp = client.post(
        "/api/v1/jobs/",
        json={
            "title": "Backend Engineer",
            "company": "Company A",
            "description": "Python FastAPI SQL Docker",
            "location": "Remote",
            "visibility": "public",
            "status": "open",
        },
        headers=_auth_header(recruiter_a),
    )
    assert job_resp.status_code == 201
    job_id = job_resp.json()["id"]
    assert job_resp.json()["organization_id"] == company_a.id

    # Company A sees its job; Company B sees empty list.
    assert len(client.get("/api/v1/company/jobs", headers=_auth_header(recruiter_a)).json()) == 1
    assert client.get("/api/v1/company/jobs", headers=_auth_header(recruiter_b)).json() == []

    # Company B cannot modify Company A's job.
    update_forbidden = client.put(
        f"/api/v1/jobs/{job_id}",
        json={"status": "closed"},
        headers=_auth_header(recruiter_b),
    )
    assert update_forbidden.status_code == 403

    # Student cannot access company endpoints.
    assert client.get("/api/v1/company/jobs", headers=_auth_header(student)).status_code == 403


def test_student_portal_profile_skills_matches_and_gap(client, db_session):
    student = _create_user(
        db_session,
        email="grad@uni.edu",
        full_name="Grad Student",
        role=UserRole.STUDENT,
    )
    recruiter = _create_user(
        db_session,
        email="hr@corp.com",
        full_name="Corp HR",
        role=UserRole.COMPANY,
    )

    db_session.add(
        Resume(
            user_id=student.id,
            original_filename="grad.pdf",
            stored_filename="grad_safe.pdf",
            file_path="grad_safe.pdf",
            file_type="pdf",
            status="processed",
            extracted_text="Built microservices using Python, FastAPI, and PostgreSQL.",
            created_at=datetime.now(timezone.utc),
        )
    )
    db_session.add(
        Job(
            title="Platform Engineer",
            company="Corp",
            description="Requires Python, FastAPI, Docker, and Kubernetes.",
            location="Hybrid",
            created_by=recruiter.id,
            status="open",
            visibility="public",
        )
    )
    db_session.commit()

    profile = client.get("/api/v1/students/me/profile", headers=_auth_header(student))
    assert profile.status_code == 200
    assert profile.json()["resume_count"] == 1
    assert "python" in [s.lower() for s in profile.json()["skills"]]

    skills = client.get("/api/v1/students/me/skills", headers=_auth_header(student))
    assert skills.status_code == 200
    assert skills.json()["resume_count"] == 1
    assert len(skills.json()["skills"]) >= 2

    matches = client.get("/api/v1/students/me/job-matches", headers=_auth_header(student))
    assert matches.status_code == 200
    assert len(matches.json()) == 1
    assert matches.json()[0]["title"] == "Platform Engineer"

    gap = client.get("/api/v1/students/me/skill-gap", headers=_auth_header(student))
    assert gap.status_code == 200
    assert gap.json()["jobs_analyzed"] == 1
    assert gap.json()["gap_count"] >= 1

    # Non-student company user cannot call student endpoints.
    assert client.get("/api/v1/students/me/profile", headers=_auth_header(recruiter)).status_code == 403
