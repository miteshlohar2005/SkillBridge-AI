# SkillBridge AI — Security, Privacy & Authorization Architecture

---

## 1. Security Vulnerabilities Status (Phase 0 Findings -> Phase 1 Remediations)

| Severity | Finding | Phase 1 Resolution Status |
| :--- | :--- | :--- |
| **CRITICAL** | Unauthenticated `POST /api/v1/jobs/` allowed anonymous job creation. | **FIXED** — Protected `POST`/`PUT`/`DELETE /jobs/*` with `require_roles(COMPANY, ADMIN)` + ownership check; `GET /jobs/*` requires `get_current_user`. |
| **HIGH** | Unsafe default `JWT_SECRET="dev-secret-key"` if env var was unset. | **FIXED** — Removed fallback; `get_jwt_secret()` and lifespan `validate_security_settings()` fail fast if missing, placeholder, or `< 32` chars. |
| **HIGH** | `create_access_token()` hardcoded `minutes=60` ignoring config. | **FIXED** — Uses `ACCESS_TOKEN_EXPIRE_MINUTES`; adds `role`, `type="access"`, `iat`, `jti`; validates claims on decode. |
| **HIGH** | No RBAC (`User` had no `role` or approval workflow). | **FIXED** — Added `UserRole` (`student`, `company`, `college`, `admin`), `ApprovalStatus`, admin provisioning CLI, `/api/v1/admin/users/*`, and `require_roles()`. |
| **HIGH** | Upload trusted `Content-Type`, lacked size cap, and used unsanitized `file.filename`. | **FIXED** — Validates `.pdf` extension, `%PDF-` signature, `MAX_RESUME_UPLOAD_BYTES` bounded read, PyMuPDF parseability, and `uuid4().hex.pdf` storage. |
| **MEDIUM** | `echo=True` on SQLAlchemy engine; `DEBUG=True` default. | **FIXED** — `DEBUG=False` and `SQLALCHEMY_ECHO=False` defaults; sanitized 500 handler in `main.py`. |
| **MEDIUM** | No rate limiting on auth endpoints. | **FIXED (Single-Worker)** — Sliding-window rate limiter on `/auth/login` and `/auth/register` (`429` + `Retry-After`). Redis backing scheduled for Phase 3/6. |
| **MEDIUM** | `UserCreate.password` lacked min-length; silent >72-byte bcrypt truncation. | **FIXED** — Backend enforces `min_length=8`; passwords pre-hashed with SHA-256 (`$sha256-bcrypt$`) preserving full entropy with legacy hash fallback. |
| **LOW** | `alembic.ini` placeholder password; wildcard CORS methods/headers; `?question=` query param. | **FIXED** — `alembic.ini` cleaned & overridden in `env.py`; CORS restricted to explicit methods/headers; `/assistant` moved to JSON body `CareerAssistantRequest`. |
| **MEDIUM (OPEN)** | JWT stored in browser `localStorage` (`access_token`); `next@14.2.15` npm advisory. | **OPEN (Phase 2/6)** — Migrate to `HttpOnly` refresh cookies and patch Next.js version. |

---

## 2. Target Authorization Matrix (RBAC + Multi-Tenant Isolation) [PROPOSED]

| Resource / Action | `student` | `company` | `college` | `admin` |
| :--- | :---: | :---: | :---: | :---: |
| Own profile & account (`GET/PUT/DELETE /users/me`) | Yes | Yes | Yes | Yes |
| Upload/manage own resumes | Yes | No | No | Read (audit) |
| View public/college-eligible jobs | Yes | Own org | Cohort view | All |
| Create/edit/delete jobs & industry projects | No | Own org only | No | All |
| View candidate rankings / applications | No | Applicants to own org | Own college cohort | All |
| Generate roadmaps, tailored CVs, mock interviews | Yes | No | No | Test/Admin |
| Manage college cohorts & institutional KB | No | No | Own org only | All |
| Manage users, verify orgs, view audit logs, trigger KB eval | No | No | No | Yes |

### Multi-Tenant Isolation Controls
1. **Relational Enforcement:** Every repository method for tenant-owned entities (`jobs`, `projects`, `cohorts`, `applications`) requires `organization_id` from the authenticated user's verified token/DB record—never trusting a `tenant_id` supplied in the request body.
2. **Vector Isolation (Qdrant):** Mandatory payload filter injected at the retriever layer (`QdrantFilter`) ensuring a query can only match `visibility="global"` OR `(visibility="tenant" AND tenant_id == actor.organization_id)` OR `(visibility="private" AND owner_id == actor.id)`.
3. **Upload & Parsing Hardening:** Enforce `MAX_UPLOAD_BYTES` (e.g., 5 MB) via streaming chunk read, verify `%PDF-` / DOCX ZIP magic headers, strip path components via `Path(name).name`, store by UUID only, and execute parsing inside timeout-bounded handlers.
4. **Auth Hardening:** Short-lived access tokens (`15–30 min`) + `HttpOnly; SameSite=Lax; Secure` refresh cookie (or strict rotation), `jti` revocation list in Redis, password minimum 10 chars (reject >72 bytes cleanly instead of silent truncation), and per-IP/per-user rate limiting via Redis.
5. **PII & Audit Compliance:** Redact emails/phones before sending analytics aggregates; log all auth failures, role changes, org verifications, job/project mutations, and resume deletions to `audit_logs`.
