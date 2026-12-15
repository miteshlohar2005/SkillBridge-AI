# SkillBridge AI — API Reference (Existing & Proposed)

Base prefix: `/api/v1` (plus root health `GET /`).

---

## 1. Verified Endpoints (Phase 1 + Phase 2/2.1) [VERIFIED]

| Method | Path | Auth / RBAC | Status / Notes |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | No | Returns `{"message": "SkillBridge AI API is running!", "version": "1.1.0"}` |
| `GET` | `/api/v1/health` | No | Executes `SELECT 1` DB connectivity check (`503` on failure) |
| `POST` | `/api/v1/auth/register` | No (Rate-limited) | Student auto-approved; company/college created `pending`; `admin` rejected (`403`) |
| `POST` | `/api/v1/auth/login` | No (Rate-limited) | Rejects `pending`/`rejected`/`inactive` (`403`); returns JWT using `ACCESS_TOKEN_EXPIRE_MINUTES` |
| `GET` | `/api/v1/auth/me` | Bearer | Returns current `UserResponse` |
| `GET` | `/api/v1/users/me` | Bearer | Returns current user profile |
| `PUT` | `/api/v1/users/me` | Bearer | Updates `full_name` / `email` |
| `DELETE` | `/api/v1/users/me` | Bearer | Sets `is_active = False` |
| `GET` | `/api/v1/organizations/` | Bearer | Lists caller's active organizations |
| `POST` | `/api/v1/organizations/` | `admin` | Creates organization (`201`; `409` on duplicate name) |
| `GET` | `/api/v1/organizations/{org_id}` | Member or `admin` | Returns organization details (`403` for non-members) |
| `PUT` | `/api/v1/organizations/{org_id}` | `admin` | Updates organization fields |
| `DELETE` | `/api/v1/organizations/{org_id}` | `admin` | Deletes organization |
| `POST` | `/api/v1/organizations/{org_id}/members` | `admin` | Adds member to organization |
| `GET` | `/api/v1/organizations/{org_id}/members` | Member or `admin` | Lists organization memberships |
| `GET` | `/api/v1/admin/statistics` | `admin` | Platform aggregate counts (organizations, users by role, pending approvals, jobs, resumes) |
| `GET` | `/api/v1/admin/organizations` | `admin` | Paginated organization list with member counts |
| `POST` | `/api/v1/admin/organizations/{org_id}/verify` | `admin` | Marks organization verified |
| `GET` | `/api/v1/admin/users` | `admin` | Paginated user list (zero secrets/password hashes exposed) |
| `GET` | `/api/v1/admin/users/pending` | `admin` | Lists pending company/college registrations |
| `POST` | `/api/v1/admin/users/{user_id}/approve` | `admin` | Approves and activates pending user |
| `POST` | `/api/v1/admin/users/{user_id}/reject` | `admin` | Rejects and deactivates user |
| `PATCH` | `/api/v1/admin/users/{user_id}/role` | `admin` | Updates role (blocks admin self-demotion) |
| `GET` | `/api/v1/college/profile` | `college`, `admin` | Caller's isolated college organization summary |
| `GET` | `/api/v1/college/cohorts` | `college`, `admin` | Lists cohorts scoped strictly to caller's college |
| `POST` | `/api/v1/college/cohorts` | `college`, `admin` | Creates cohort scoped to caller's college (`201`) |
| `GET` | `/api/v1/college/departments` | `college`, `admin` | Lists departments scoped strictly to caller's college |
| `POST` | `/api/v1/college/departments` | `college`, `admin` | Creates department scoped to caller's college (`201`) |
| `GET` | `/api/v1/college/students` | `college`, `admin` | Lists enrolled student summaries + skills strictly within caller's college |
| `GET` | `/api/v1/company/profile` | `company`, `admin` | Caller's company summary & job counts |
| `GET` | `/api/v1/company/jobs` | `company`, `admin` | Lists jobs owned by caller's company organization or created by caller |
| `GET` | `/api/v1/students/me/profile` | `student`, `admin` | Student profile + org/cohort + resume count + extracted skills |
| `GET` | `/api/v1/students/me/skills` | `student`, `admin` | Categorized taxonomy skills across student's resumes |
| `GET` | `/api/v1/students/me/job-matches` | `student`, `admin` | Ranks open jobs by deterministic skill fit against student resumes |
| `GET` | `/api/v1/students/me/skill-gap` | `student`, `admin` | Aggregate skill gap analysis vs. open jobs |
| `POST` | `/api/v1/resumes/upload` | `student`, `admin` | Validates `.pdf`, `%PDF-`, size limit, PyMuPDF parse; stores UUID filename |
| `GET` | `/api/v1/resumes/` | `student`, `admin` | Lists current user's resumes (`file_path` omitted) |
| `GET` | `/api/v1/resumes/{resume_id}` | `student`, `admin` (owner) | Fetches owned resume metadata |
| `DELETE` | `/api/v1/resumes/{resume_id}` | `student`, `admin` (owner) | Deletes owned resume DB record and file |
| `GET` | `/api/v1/resumes/{resume_id}/analysis` | `student`, `admin` (owner) | Returns `{name, skills}` using unified taxonomy |
| `POST` | `/api/v1/jobs/` | `company`, `admin` | Creates job posting recording `created_by`, `organization_id`, `status`, `visibility` |
| `GET` | `/api/v1/jobs/` | Bearer | Lists job postings (newest first) |
| `GET` | `/api/v1/jobs/{job_id}` | Bearer | Gets job by ID |
| `PUT` | `/api/v1/jobs/{job_id}` | `company` (owner/org member), `admin` | Updates owned job posting (`status`, `visibility`, description, etc.) |
| `DELETE` | `/api/v1/jobs/{job_id}` | `company` (owner/org member), `admin` | Deletes owned job posting |
| `GET` | `/api/v1/jobs/{job_id}/skills` | Bearer | Splits `required_skills` CSV string |
| `POST` | `/api/v1/jobs/{job_id}/match/{resume_id}` | `student`, `admin` (owner) | Returns `{match_score, matched_skills, missing_skills}` |
| `POST` | `/api/v1/jobs/{job_id}/career-analysis/{resume_id}` | `student`, `admin` (owner) | Adds `skill_gap_count` & recommendations |
| `POST` | `/api/v1/jobs/{job_id}/ai-advice/{resume_id}` | `student`, `admin` (owner) | Groq advice (`503` if unconfigured, `429`/`502` on upstream failure) |
| `POST` | `/api/v1/jobs/{job_id}/assistant/{resume_id}` | `student`, `admin` (owner) | **JSON body `{question}`**; Chroma RAG + Groq (`503`/`429`/`502` on errors) |
| `POST` | `/api/v1/market/scan` | `student`, `admin` (owner) | Live SerpApi Google Jobs + Trends ROI scan |
| `POST` | `/api/v1/cv/tailor` | `student`, `admin` (owner) | Groq tailored JSON CV + provenance checks + ATS score |
| `POST` | `/api/v1/cv/render/pdf` | `student`, `admin` | Renders `TailoredCV` to PDF bytes |
| `POST` | `/api/v1/cv/render/docx` | `student`, `admin` | Renders `TailoredCV` to DOCX bytes |
| `GET` | `/api/v1/cv/job-search` | `student`, `admin` | Searches Google Jobs via SerpApi |

---

## 2. Proposed Endpoints for SkillBridge AI [PROPOSED]

### Auth & Organizations
- `POST /api/v1/auth/refresh` — Rotate refresh token & issue new access JWT.
- `POST /api/v1/auth/logout` — Revoke refresh token / JTI.
- `POST /api/v1/organizations/` — Register Company or College organization (pending admin verification).
- `GET /api/v1/organizations/me` — Get current tenant details.

### Student Portal
- `DELETE /api/v1/resumes/{resume_id}` — Delete resume + associated Qdrant chunks.
- `GET /api/v1/resumes/{resume_id}/parsed` — Structured resume sections + normalized taxonomy skills.
- `POST /api/v1/roadmaps/generate` — Generate persisted Learning Roadmap from skill gap + market scan + Qdrant resources.
- `GET /api/v1/roadmaps/` & `PATCH /api/v1/roadmaps/{id}/milestones/{milestone_id}` — Track learning progress.
- `POST /api/v1/interviews/sessions` — Start AI mock interview session (role, resume, difficulty).
- `POST /api/v1/interviews/sessions/{session_id}/turn` — Submit answer, receive grounded evaluation & next question.
- `POST /api/v1/assistant/sessions` & `POST /api/v1/assistant/sessions/{session_id}/messages` — Multi-turn Agentic RAG chat returning `{answer, citations[], trace[]}` (replaces query-param `/assistant`).
- `POST /api/v1/jobs/{job_id}/apply` — Apply to job with resume/tailored CV.

### Company Portal
- `POST /api/v1/jobs/` (Secured: `company`, `admin`) — Create company-scoped job posting.
- `PUT /api/v1/jobs/{job_id}` & `DELETE /api/v1/jobs/{job_id}` (Owner company / admin).
- `GET /api/v1/jobs/{job_id}/candidates` (Owner company) — Hybrid RAG + reranked candidate matches with explainable citations.
- `POST /api/v1/projects/` & `GET /api/v1/projects/` — Industry Project Marketplace CRUD.
- `POST /api/v1/projects/{project_id}/apply` & `POST /api/v1/projects/{project_id}/submissions/{sub_id}/verify`.

### College & Placement Portal
- `GET /api/v1/college/cohorts` & `POST /api/v1/college/cohorts/import` — Manage student cohorts.
- `GET /api/v1/college/analytics/skill-gaps` — Aggregate batch skill coverage vs. target roles & market demand.
- `POST /api/v1/college/knowledge/upload` — Ingest institutional placement docs into tenant-isolated Qdrant namespace.

### Admin Dashboard
- `GET /api/v1/admin/users` & `PATCH /api/v1/admin/users/{id}` — Role/active status management.
- `PATCH /api/v1/admin/organizations/{id}/verify` — Approve companies & colleges.
- `POST /api/v1/admin/rag/ingest` & `GET /api/v1/admin/rag/eval-runs` — Manage global KB & view RAG evaluation metrics.
- `GET /api/v1/admin/audit-logs` — Query immutable security audit logs.
- `GET /api/v1/health/ready` — Readiness probe verifying PostgreSQL, Qdrant, and Redis.
