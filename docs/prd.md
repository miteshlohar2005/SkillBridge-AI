# SkillBridge AI — Product Requirements Document (PRD)

**Product Name:** SkillBridge AI — Industry-Academia Intelligence Platform  
**Version:** 2.0 (Target Architecture Specification)  
**Baseline:** Existing SkillRadar / AI Career Intelligence Platform MVP (`v1.0.0`)

---

## 1. Product Vision & Problem Statement

Students graduate with academic transcripts that rarely map cleanly to real-time industry hiring expectations. Companies struggle to screen high volumes of unstructured student resumes and discover project-ready talent. College placement cells lack unified analytics to align curriculum and training with live hiring demand.

**SkillBridge AI** unifies students, companies, and educational institutions on a single, source-grounded Agentic RAG platform:
- **Students** gain verified resume intelligence, live market skill-gap ROI, personalized learning roadmaps, ATS-safe CV tailoring, AI mock interview prep, and industry project opportunities.
- **Companies** gain role-scoped job and industry-project publishing, AI-assisted candidate matching with explainable evidence, and structured shortlisting.
- **Colleges / Placement Cells** gain cohort-wide skill-gap heatmaps, placement readiness tracking, curriculum alignment insights, and verified student-company bridging.
- **Platform Administrators** gain tenant governance, RBAC administration, RAG knowledge base curation, evaluation telemetry, and audit compliance.

---

## 2. Target Personas & Portals

| Persona | Portal | Primary Jobs-to-be-Done |
| :--- | :--- | :--- |
| **Student / Candidate** | Student Portal | Upload & parse resumes, run skill-gap & market scans, follow personalized learning roadmaps, tailor ATS CVs, practice AI interviews, apply to jobs & industry projects. |
| **Company Recruiter / Hiring Manager** | Company Portal | Post jobs and industry micro-projects, review AI-ranked candidate matches with grounded evidence, manage applicant pipelines. |
| **College Placement Officer / Faculty** | College & Placement Portal | Manage student cohorts, view aggregate placement readiness & skill gaps, endorse verified skills/projects, curate institutional career knowledge. |
| **Platform Admin** | Admin Dashboard | Manage organizations/tenants, users/roles, knowledge base ingestion, RAG evaluation metrics, system health, and audit logs. |

---

## 3. Core Functional Requirements

### FR-1: Identity, Multi-Tenancy & RBAC
- Support 4 primary roles: `student`, `company`, `college`, `admin`.
- Support organization/tenant scoping (`institutions`, `companies`) with strict data isolation.
- Support secure registration, login, token refresh, logout/revocation, profile management, and account deactivation.

### FR-2: Student Portal Capabilities
1. **Resume Intelligence (Enhanced):** Multi-format upload (PDF, DOCX) with magic-byte & size validation, structured section parsing (experience, education, projects, skills), canonical skill extraction, and CRUD management.
2. **Job Matching & Skill Gap Analysis:** Hybrid semantic + taxonomy skill matching against internal postings and live SerpApi postings, displaying matched skills, missing skills, explainable evidence, and priority weighting.
3. **Live Market Intelligence (Preserved & Extended):** Preserve existing `MarketScan` jobs-unlocked-per-week + Google Trends momentum engine with cached SerpApi queries.
4. **ATS CV Builder (Preserved & Extended):** Preserve existing provenance-verified CV tailoring (`cv_tailor.py`) and PDF/DOCX export (`cv_render.py`); add inline preview editing and version history.
5. **Personalized Learning Roadmap:** Persistable, milestone-driven learning plans generated from skill gaps, market ROI, and curated RAG learning resources, with progress tracking.
6. **AI Interview Preparation:** Role- and resume-grounded mock interview sessions (technical, behavioral, system design), adaptive follow-ups, rubric-based feedback, and cited knowledge explanations.
7. **Career Assistant (Upgraded to Agentic RAG):** Multi-turn conversational assistant with persistent session memory, citations to resume sections/job requirements/knowledge chunks, and strict out-of-scope & anti-hallucination guardrails.
8. **Industry Project Marketplace (Student View):** Browse, apply to, and submit deliverables for real-world industry-sponsored projects to earn verifiable skill credentials.

### FR-3: Company Portal Capabilities
1. **Job Posting Management:** Authenticated creation, editing, closing, and deletion of company-scoped job postings (replacing current unauthenticated `POST /api/v1/jobs/`).
2. **Candidate Discovery & Matching:** Rank opted-in/applicant students against job requirements using hybrid retrieval + reranking with transparent skill-overlap and semantic explanations.
3. **Industry Project Publishing:** Create scoped industry capstone/micro-projects, review student proposals, and issue completion verifications.

### FR-4: College & Placement Portal Capabilities
1. **Cohort & Student Management:** Onboard student cohorts belonging to the institution tenant, track resume completeness and readiness scores.
2. **Placement Analytics & Skill Gap Heatmaps:** Aggregate cohort skill coverage vs. target roles and live market demand (e.g., percentage of batch lacking Docker/SQL/System Design).
3. **Placement Drives & Institutional Knowledge Base:** Upload institution-specific placement guides, interview archives, and resume templates isolated to the college tenant.

### FR-5: Admin Dashboard Capabilities
1. **User & Tenant Governance:** Activate/deactivate users, approve company/college organizations, assign roles.
2. **RAG Knowledge Base Management:** Ingest, re-index, version, and inspect Qdrant document collections (`career_knowledge`, `learning_resources`, `interview_bank`, `job_postings`).
3. **RAG Quality & System Observability:** View RAGAS/retrieval evaluation scores, LLM latency/rate-limit telemetry, SerpApi cache hit rates, and immutable security audit logs.

---

## 4. Non-Functional Requirements

| Category | Requirement |
| :--- | :--- |
| **Security** | Strict RBAC + tenant isolation on all endpoints and Qdrant vector queries (`tenant_id`/`visibility` filters); zero hardcoded secrets; strict upload validation; rate limiting. |
| **AI Grounding** | Every RAG claim must reference retrieved chunk IDs/sources; CV tailoring must retain deterministic provenance verification (`enforce_provenance`); zero fabricated mock AI outputs. |
| **Performance** | Standard CRUD APIs < 300ms p95; hybrid Qdrant retrieval + reranking < 800ms; async background ingestion for heavy PDF parsing/indexing. |
| **Scalability** | Stateless FastAPI workers; Qdrant with HNSW indexing; PostgreSQL with Alembic migrations; Docker Compose for local/staging and container-ready production deployment. |
| **Observability** | Structured JSON logs with correlation IDs, audit trail for sensitive mutations, healthchecks verifying DB + Qdrant connectivity. |
| **Accessibility & UX** | Responsive mobile + desktop navigation, WCAG AA contrast, clear loading/error/empty states across all portals. |

---

## 5. Preserved Working Capabilities (Non-Regression Contract)
The following verified MVP features MUST remain functional throughout transformation:
- JWT auth (`/api/v1/auth/register`, `/login`, `/me`) and user profile (`/api/v1/users/me`).
- PDF resume upload, PyMuPDF extraction, and skill extraction (`/api/v1/resumes/*`).
- Job listing, detail, skill matching, and career analysis (`/api/v1/jobs/*`).
- Live SerpApi market scan (`/api/v1/market/scan`) and job search (`/api/v1/cv/job-search`).
- Provenance-guarded ATS CV tailoring and PDF/DOCX export (`/api/v1/cv/tailor`, `/render/pdf`, `/render/docx`).
