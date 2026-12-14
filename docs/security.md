# SkillBridge AI — Security, Privacy & Authorization Architecture

---

## 1. Security Vulnerabilities Identified in Current Codebase [VERIFIED]

| Severity | Finding | File Evidence |
| :--- | :--- | :--- |
| **CRITICAL** | Unauthenticated `POST /api/v1/jobs/` allows anonymous users to create job records. | [backend/app/api/v1/jobs.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/api/v1/jobs.py#L30-L42) |
| **HIGH** | Unsafe default `JWT_SECRET="dev-secret-key"` if env var is unset; no startup environment validation. | [backend/app/core/config.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/core/config.py#L17) |
| **HIGH** | `create_access_token()` hardcodes `minutes=60` and ignores `ACCESS_TOKEN_EXPIRE_MINUTES`. | [backend/app/utils/security.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/utils/security.py#L13-L27) |
| **HIGH** | No RBAC (`User` has no `role` or `organization_id`); no company/college/admin separation. | [backend/app/models/user.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/models/user.py#L7-L14) |
| **HIGH** | File upload trusts spoofable `file.content_type == "application/pdf"`, has no max file size limit (DoS via `file.file.read()`), and uses unsanitized `file.filename` in disk path (`f"{uuid4()}_{file.filename}"`). | [backend/app/services/resume_service.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/services/resume_service.py#L25-L42) |
| **MEDIUM** | JWT stored in browser `localStorage` (`access_token`), vulnerable to exfiltration if any XSS occurs. | [frontend/lib/auth-context.tsx](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/frontend/lib/auth-context.tsx#L34), [frontend/lib/api.ts](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/frontend/lib/api.ts#L14) |
| **MEDIUM** | `echo=True` on SQLAlchemy engine logs raw SQL to stdout; `DEBUG=True` default. | [backend/app/database/database.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/database/database.py#L4) |
| **MEDIUM** | No rate limiting on `/auth/login`, `/auth/register`, or expensive LLM/SerpApi endpoints (`/market/scan`, `/cv/tailor`, `/assistant`). | `backend/app/api/v1/*` |
| **MEDIUM** | `UserCreate.password` has no backend min-length/complexity validation; `_normalize_password_for_bcrypt` silently truncates >72 bytes. | [backend/app/schemas/user.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/schemas/user.py#L4-L7), [security.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/utils/security.py#L7-L10) |
| **LOW** | `alembic.ini` contains placeholder `postgres:password`; CORS permits `allow_methods=["*"]` & `allow_headers=["*"]`; `question` passed in URL query string on `/assistant`. | [alembic.ini](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/alembic.ini#L89), [main.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/main.py#L22-L28), [jobs.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/api/v1/jobs.py#L233) |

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
