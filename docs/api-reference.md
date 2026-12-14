# SkillBridge AI — API Reference (Existing & Proposed)

Base prefix: `/api/v1` (plus root health `GET /`).

---

## 1. Existing Implemented Endpoints [VERIFIED]

| Method | Path | Auth Required | Status / Notes |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | No | Returns `{"message": "SkillRadar API is running!"}` |
| `GET` | `/api/v1/health` | No | Static JSON; no DB/vector health check |
| `POST` | `/api/v1/auth/register` | No | Registers user; no password min-length on backend |
| `POST` | `/api/v1/auth/login` | No | Returns bearer JWT (hardcoded 60m expiry) |
| `GET` | `/api/v1/auth/me` | Bearer | Returns `{id, full_name, email}` |
| `GET` | `/api/v1/users/me` | Bearer | Duplicate of `/auth/me` |
| `PUT` | `/api/v1/users/me` | Bearer | Updates `full_name` / `email` (no UI) |
| `DELETE` | `/api/v1/users/me` | Bearer | Sets `is_active = False` (no UI) |
| `POST` | `/api/v1/resumes/upload` | Bearer | Uploads PDF, extracts text via PyMuPDF |
| `GET` | `/api/v1/resumes/` | Bearer | Lists current user's resumes |
| `GET` | `/api/v1/resumes/{resume_id}/analysis` | Bearer (owner) | Returns `{name, skills}` using 21-skill regex |
| `POST` | `/api/v1/jobs/` | **NONE (BUG)** | Unauthenticated job creation |
| `GET` | `/api/v1/jobs/` | No | Lists all jobs (no pagination) |
| `GET` | `/api/v1/jobs/{job_id}` | No | Gets job by ID |
| `GET` | `/api/v1/jobs/{job_id}/skills` | No | Splits `required_skills` CSV string |
| `POST` | `/api/v1/jobs/{job_id}/match/{resume_id}` | Bearer (resume owner) | Returns `{match_score, matched_skills, missing_skills}` |
| `POST` | `/api/v1/jobs/{job_id}/career-analysis/{resume_id}` | Bearer (resume owner) | Adds `skill_gap_count` & flat `recommendations` |
| `POST` | `/api/v1/jobs/{job_id}/ai-advice/{resume_id}` | Bearer (resume owner) | Groq advice (uses `groq/compound`) or template fallback |
| `POST` | `/api/v1/jobs/{job_id}/assistant/{resume_id}` | Bearer (resume owner) | **Query param `?question=`**; stateless RAG + Groq |
| `POST` | `/api/v1/market/scan` | Bearer (resume owner) | Live SerpApi Google Jobs + Trends ROI scan |
| `POST` | `/api/v1/cv/tailor` | Bearer (resume owner) | Groq tailored JSON CV + provenance checks + ATS score |
| `POST` | `/api/v1/cv/render/pdf` | Bearer | Renders `TailoredCV` to PDF bytes |
| `POST` | `/api/v1/cv/render/docx` | Bearer | Renders `TailoredCV` to DOCX bytes |
| `GET` | `/api/v1/cv/job-search` | Bearer | Searches Google Jobs via SerpApi |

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
