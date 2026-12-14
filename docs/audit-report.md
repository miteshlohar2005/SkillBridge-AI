# SkillBridge AI — Phase 0 Repository Audit Report

> **Audit Scope:** Read-only inspection of the entire repository (`C:\Users\lohar\Desktop\SkillBridge AI`), including documentation PDFs, backend, frontend, infrastructure, tests, and safe non-destructive checks.  
> **Repository:** `https://github.com/miteshlohar2005/SkillBridge-AI` (local HEAD `8289523`, 1 commit behind `origin/main` at audit time).  
> **Audit Policy:** Every finding below is strictly distinguished as **[VERIFIED]** (directly observed in files or command output) or **[PROPOSED]** (target improvement for Phase 1+).

---

## 1. Executive Summary

The repository currently hosts **SkillRadar** (originally initiated as **AI Career Intelligence Platform**), a working MVP comprising a FastAPI backend, a Next.js 14 frontend, SQLAlchemy ORM (SQLite by default, Postgres 16 in Docker Compose), ChromaDB for a 5-document static RAG knowledge base, Groq LLM integration, and SerpApi integration for live Google Jobs/Trends market intelligence and ATS CV tailoring.

While the core hackathon features (`market_intelligence.py`, `cv_tailor.py`, `cv_render.py`) are cleanly engineered and well-tested in isolation, the codebase is **not yet production-ready** for a multi-tenant **SkillBridge AI — Industry-Academia Intelligence Platform** serving Students, Companies, Colleges/Placement Cells, and Admins:

1. **Multi-Tenancy & RBAC Absent:** No user roles (`student`, `company`, `college`, `admin`), no tenant isolation, and `POST /api/v1/jobs/` is completely unauthenticated.
2. **RAG Pipeline is Rudimentary:** Only 5 hardcoded documents in `career_knowledge.py`, no chunking, no metadata filtering, no hybrid search, no reranking, no citations, no conversation memory, no evaluation harness, and ChromaDB uses default embeddings on a relative local path (`./chroma_db`).
3. **Blueprint vs. Implementation Drift:** The PDFs in `Project Documentation/` and `AI_Career_Intelligence_Platform_Blueprint.pdf` describe spaCy, SkillNER, scikit-learn, XGBoost, LangChain, Redis, Celery, Prometheus/Grafana, and Kubernetes—**none of which exist in `backend/requirements.txt` or application code**.
4. **License & Attribution Gap:** No `LICENSE` file exists in the repository, and author/project names diverge across files (`AI Career Intelligence Platform` by `Akshay Mohan` in `Project Documentation/*.pdf`, `SkillRadar` in `README.md`/`HACKATHON.md`, and `SkillBridge AI` in Git remote/commit).

---

## 2. Repository Structure & Documentation Inventory

### 2.1 Root & Documentation Files [VERIFIED]
| Path | Purpose & Observation |
| :--- | :--- |
| [README.md](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/README.md) | Documents "SkillRadar", local/Docker run instructions, env vars, and known limitations (no employer/admin role separation, Alembic not wired up). |
| [HACKATHON.md](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/HACKATHON.md) | SerpApi India Hackathon 2026 submission ("Knowledge & Public Interest"). Discloses Anthropic Claude used in development and Groq `openai/gpt-oss-20b` at runtime. |
| [AI_Career_Intelligence_Platform_Blueprint.pdf](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/AI_Career_Intelligence_Platform_Blueprint.pdf) | 3-page blueprint outlining Phase 1 MVP (PyMuPDF, spaCy, SkillNER, Next.js, Recharts), Phase 2 ML (XGBoost/RF, O*NET), Phase 3 AI+RAG (ChromaDB, Sentence Transformers, Celery+Redis, Prometheus+Grafana). |
| `Project Documentation/` (10 subfolders, 10 PDFs) | `01_Business` through `10_User_Guides`. All prepared by **Akshay Mohan** (v1.0) for "AI Career Intelligence Platform". Describe conceptual schemas (`Skills`, `ResumeSkills`, `JobMatches`, `LearningRoadmaps`, `ChatHistory`) and endpoints (`/api/salary/predict`, `/api/learning/generate`) that are **not implemented** in the codebase. |
| [docker-compose.yml](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/docker-compose.yml) | Defines `db` (`postgres:16-alpine`), `backend`, and `frontend` with named volumes `postgres_data`, `chroma_data`, `resumes_data`. |
| [.env.example](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/.env.example), [backend/.env.example](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/.env.example), [frontend/.env.local.example](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/frontend/.env.local.example) | Template environment configs (no live secrets committed). |
| [.gitignore](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/.gitignore) | Ignores `.env`, `*.db`, `chroma_db/`, `backend/storage/`, `node_modules/`, `.next/`, `venv/`. |

### 2.2 License & Attribution Verification [VERIFIED]
- **License:** **Missing.** No `LICENSE` or `COPYING` file exists in the repository.
- **Attribution:**
  - `Project Documentation/*.pdf` explicitly state: `Prepared By: Akshay Mohan`.
  - `HACKATHON.md` discloses: AI tools used in development (`Claude (Anthropic)`), runtime LLM (`openai/gpt-oss-20b` on Groq), and SerpApi integration.
  - `git log` shows `8289523` (`Initial commit - SkillBridge AI`) authored by `miteshlohar2005 <miteshlohar2019@gmail.com>`.
- **Action Required:** Clarify and add an explicit `LICENSE` and `NOTICE` / attribution header preserving original author credit (`Akshay Mohan` / SkillRadar contributors) before redistribution or commercial deployment.

---

## 3. Technology Stack Comparison (Documented vs. Implemented) [VERIFIED]

| Layer | Planned in PDFs / Blueprint | Actually Implemented in Code |
| :--- | :--- | :--- |
| Frontend | Next.js 15, Tailwind, Recharts | `next==14.2.15`, `react==18.3.1`, `typescript==5.5.4`, `tailwindcss==^3.4.13`, `react-markdown==^10.1.0`, `remark-gfm==^4.0.1` (No Recharts) |
| Backend | FastAPI, Celery + Redis | `fastapi==0.141.1`, `uvicorn[standard]==0.52.4`, `pydantic==2.13.5` (No Celery/Redis) |
| Database | PostgreSQL + Alembic | `sqlalchemy==2.0.52`, `psycopg2-binary==2.9.10`; defaults to `sqlite:///./app.db`. `alembic/` scripts exist, `alembic` **not** in `requirements.txt`. |
| Auth | JWT + bcrypt + RBAC | `python-jose==3.5.0`, `passlib==1.7.4`, `bcrypt==4.3.0`. No RBAC. |
| PDF / Docs | PyMuPDF | `pymupdf==1.28.2`, `fpdf2==2.8.9`, `python-docx==1.2.0` |
| NLP / ML | spaCy, SkillNER, scikit-learn, XGBoost | **None installed.** Uses regex matching (`resume_analyzer.py`, `skill_taxonomy.py`). |
| AI / RAG | LangChain, Sentence Transformers, OpenAI/Gemini, ChromaDB | `groq==1.7.0`, `chromadb==1.5.9` (default ONNX embeddings). No LangChain/LangGraph. |
| External Data | N/A | SerpApi (`https://serpapi.com/search.json`) via `httpx==0.28.1` with local file cache. |
| DevOps / Obs | Docker, Nginx, K8s, Prometheus/Grafana, GitHub Actions | `Dockerfile` (backend & frontend), `docker-compose.yml`. No Nginx, K8s, CI/CD, or monitoring. |

---

## 4. Backend File-Level Audit [VERIFIED]

### 4.1 Core, Config, and Database
- [backend/app/main.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/main.py):
  - Calls `create_db_tables()` and `load_career_knowledge()` synchronously at module import time (lines 30–31), slowing startup/testing and coupling import to DB and ChromaDB availability.
  - CORS middleware allows `allow_methods=["*"]` and `allow_headers=["*"]` with `allow_credentials=True` (lines 22–28).
- [backend/app/core/config.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/core/config.py):
  - `JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret-key")` (line 17) — unsafe fallback if unset in production.
  - `DEBUG = True` by default (line 15).
  - `GROQ_API_KEY = os.getenv("GROQ_API_KEY") or os.getenv("OPENAI_API_KEY")` (line 20) — silently aliases OpenAI key to Groq.
- [backend/app/database/database.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/database/database.py):
  - `create_engine(DATABASE_URL, echo=True)` (line 4) hardcodes SQL query echoing, leaking query parameters/PII to stdout.
- [backend/app/database/session.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/database/session.py) & [backend/app/dependencies/database.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/dependencies/database.py):
  - Duplicate `get_db()` definitions; [auth.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/api/v1/auth.py) imports `get_db` from `app.database`, while all other routers import from `app.dependencies.database`.
- [backend/alembic/env.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/alembic/env.py) & [backend/alembic.ini](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/alembic.ini):
  - `env.py` imports `User` and `Resume` but omits `Job` (so autogenerate would miss/drop `jobs` if run cleanly).
  - `alembic.ini` line 89 contains hardcoded placeholder URL `postgresql://postgres:password@localhost:5432/career_platform`.
  - `alembic` is absent from `backend/requirements.txt`.

### 4.2 Data Models & Schemas
- [backend/app/models/user.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/models/user.py): `User(id, full_name, email, password, is_active)`. Missing `role`, `tenant_id`/`organization_id`, `created_at`, `updated_at`.
- [backend/app/models/resume.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/models/resume.py): `Resume(id, user_id, original_filename, stored_filename, file_path, file_type, status, created_at, extracted_text)`.
  - `created_at` uses `Date` (not `DateTime`), discarding timestamp precision, and uses deprecated `datetime.utcnow`.
  - `original_filename` and `stored_filename` are `String(100)`, which will overflow on long filenames (especially `f"{uuid4()}_{file.filename}"`, where UUID + `_` already consumes 37 characters).
- [backend/app/models/job.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/models/job.py): `Job(id, title, description, company, location, experience_required, required_skills)`.
  - `required_skills` is `String(255)` (insufficient for skill-rich JDs) and comma-delimited instead of normalized/JSONB.
  - Missing `created_by` / `company_id` / `tenant_id` / `created_at`.
- [backend/app/schemas/user.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/schemas/user.py): `UserCreate.password` has no length or strength validation on the backend. `UserResponse` omits `is_active` and `role`.

### 4.3 Authentication, Authorization & API Routers
- [backend/app/utils/security.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/utils/security.py):
  - `create_access_token` hardcodes `timedelta(minutes=60)` (line 15), ignoring `ACCESS_TOKEN_EXPIRE_MINUTES` imported on line 4.
  - `_normalize_password_for_bcrypt` silently truncates passwords to 72 UTF-8 bytes instead of rejecting or pre-hashing.
- [backend/app/dependencies/auth.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/dependencies/auth.py):
  - Unused `SessionLocal` import (line 7). No role verification dependency.
- [backend/app/api/v1/jobs.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/api/v1/jobs.py):
  - **`POST /api/v1/jobs/` (lines 30–42) has NO authentication!** Any unauthenticated caller can insert job postings.
  - `GET /api/v1/jobs/`, `GET /api/v1/jobs/{job_id}`, and `GET /api/v1/jobs/{job_id}/skills` are also unauthenticated.
  - `POST /api/v1/jobs/{job_id}/assistant/{resume_id}` (lines 226–278) takes `question: str` as a **query parameter** (risking URL length limits and query-string logging of PII/questions) and lacks `except RuntimeError`/`GroqError` handling (crashes with HTTP 500 if Groq errors).
- [backend/app/api/v1/resumes.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/api/v1/resumes.py) & [backend/app/services/resume_service.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/services/resume_service.py):
  - Duplicate `ResumeResponse` import in `resumes.py` line 7 & 9.
  - `upload_resume` trusts `file.content_type == "application/pdf"` (client-controlled header), performs no `%PDF-` magic-byte check, enforces no file size cap (`file.file.read()` reads unbounded bytes into RAM), and constructs `stored_filename = f"{uuid4()}_{file.filename}"` without sanitizing path traversal (`Path(file.filename).name`) or length.
  - `extract_text()` has no error handling for corrupt, scanned (image-only), or encrypted PDFs.
- [backend/app/api/v1/users.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/api/v1/users.py):
  - `PUT /api/v1/users/me` and `DELETE /api/v1/users/me` work, but have no corresponding frontend UI.
- [backend/app/api/v1/health.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/api/v1/health.py):
  - Static JSON response; does not probe PostgreSQL/SQLite or vector DB health.
- [backend/app/api/v1/market.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/api/v1/market.py) & [backend/app/api/v1/cv.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/api/v1/cv.py):
  - Properly enforce ownership via `ResumeRepository().get_by_id(db, ..., current_user.id)`.
  - `cv/render/pdf` and `cv/render/docx` require `current_user` and return downloadable binary files; `safe_filename` strips unsafe characters.

### 4.4 Business Logic & Skill Extraction Fragmentation
- **Two incompatible skill extractors exist:**
  1. [resume_analyzer.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/services/resume_analyzer.py) & [job_analyzer.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/services/resume_analyzer.py): Hardcoded 21-skill list + 14-entry `SKILL_ALIASES` in [skill_normalizer.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/services/skill_normalizer.py). Used by `/resumes/{id}/analysis` and `/jobs/*`.
  2. [skill_taxonomy.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/services/skill_taxonomy.py): 55-skill taxonomy with symbol-safe boundary regex (`(?<![A-Za-z0-9])...(?![A-Za-z0-9])`) and estimated learning weeks. Used by `/market/scan` and `/cv/tailor`.
- `extract_basic_info()` in `resume_analyzer.py` assumes `lines[0]` of extracted PDF text is the candidate's name—frequently inaccurate on multi-column or header-styled resumes.
- [recommendation_service.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/services/recommendation_service.py) is a trivial stub assigning `"priority": "high"` to every missing skill.
- [ai_service.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/services/ai_service.py) hardcodes `GROQ_MODEL = "groq/compound"` and reads `os.getenv` directly, diverging from `config.py`'s `GROQ_MODEL` (`openai/gpt-oss-20b`) used by `career_assistant.py`, `rag_service.py`, and `cv_tailor.py`.

---

## 5. Frontend File-Level Audit [VERIFIED]

| File | Audit Observations |
| :--- | :--- |
| [frontend/app/layout.tsx](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/frontend/app/layout.tsx) | Wraps app in `AuthProvider` and `Navbar`. Branded `"SkillRadar"`. |
| [frontend/components/Navbar.tsx](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/frontend/components/Navbar.tsx) | Desktop nav links (`Dashboard`, `Resumes`, `Jobs`, `Market scan`, `CV builder`) use `hidden gap-6 sm:flex` with **no mobile menu / drawer**—mobile users cannot navigate between pages via the navbar. |
| [frontend/lib/auth-context.tsx](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/frontend/lib/auth-context.tsx) & [frontend/lib/api.ts](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/frontend/lib/api.ts) | Stores JWT in `localStorage` (`access_token`), exposing tokens to any XSS payload. `api.ts` implements `matchJob` which is never called in any page. |
| [frontend/app/page.tsx](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/frontend/app/page.tsx) | Static landing page for SkillRadar with CTA to `/register` and `/login`. |
| [frontend/app/login/page.tsx](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/frontend/app/login/page.tsx) & [frontend/app/register/page.tsx](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/frontend/app/register/page.tsx) | Functional auth forms. No "Forgot password", no role selection, no OAuth/SSO. |
| [frontend/app/dashboard/page.tsx](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/frontend/app/dashboard/page.tsx) | Displays only `Resumes uploaded` and `Jobs available` counts plus a 3-step text list. Omits quick links/cards for `Market scan` and `CV builder`. |
| [frontend/app/resumes/page.tsx](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/frontend/app/resumes/page.tsx) | Bug: `statusTone` compares `status === "processed"` (lowercase), while backend sets `status="Processed"` (titlecase), rendering status badges amber (`warning`) instead of emerald (`success`). No delete, preview, or download action. |
| [frontend/app/jobs/page.tsx](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/frontend/app/jobs/page.tsx) | Lists all jobs and lets any signed-in user create a job. No search, filter, pagination, edit, or delete. |
| [frontend/app/jobs/[id]/page.tsx](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/frontend/app/jobs/%5Bid%5D/page.tsx) | Supports Career Analysis, AI Advice, and single-turn Career Assistant. Line 143 uses `<a href="/resumes">` instead of Next `<Link>`. Changing the selected resume does not clear stale analysis/advice/answer state. |
| [frontend/app/market/page.tsx](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/frontend/app/market/page.tsx) | Well-structured UI for SerpApi market scan and agent trace. `api.getResumes()` in `useEffect` (line 30) has no `.catch()` handler. Trace is displayed post-hoc after a synchronous `POST`, not streamed live (contrary to `HACKATHON.md` phrasing). |
| [frontend/app/cv-builder/page.tsx](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/frontend/app/cv-builder/page.tsx) | Supports Google Jobs search, JD input, ATS tailoring, provenance warnings, and PDF/DOCX export. `api.getResumes()` (line 109) lacks `.catch()`. Preview is read-only (no inline editing before download). |
| [frontend/components/ui.tsx](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/frontend/components/ui.tsx), [Markdown.tsx](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/frontend/components/Markdown.tsx), [CareerAnalysis.tsx](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/frontend/components/CareerAnalysis.tsx) | Clean, minimal Tailwind primitives. No modal, table, tabs, toast, sidebar layout, or data visualization components. |

---

## 6. RAG Pipeline Audit Summary [VERIFIED]

(Detailed breakdown in [rag-architecture.md](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/docs/rag-architecture.md).)

| Pipeline Stage | Current State |
| :--- | :--- |
| Document Ingestion | **Minimal/Static:** 5 hardcoded dicts in `career_knowledge.py`, upserted at module import. No resume/JD/institution/learning ingestion pipeline. |
| Resume Parsing | **PDF Only:** `pymupdf` (`page.get_text()`). No DOCX, no OCR, no structured section extraction. |
| Job Processing | **Regex Only:** Split across 21-skill (`job_analyzer.py`) and 55-skill (`skill_taxonomy.py`) keyword matchers. |
| Text Chunking | **Missing:** Documents stored unchunked. |
| Embedding Model | **Implicit Default:** ChromaDB built-in default embeddings; not explicitly configured or version-pinned. |
| Vector Database | **ChromaDB Local:** `chromadb.PersistentClient(path="./chroma_db")` (`vector_store.py`). Relative path; single collection; not Qdrant. |
| Similarity Search | **Basic Dense Top-K:** `collection.query(query_texts=[query], n_results=3)`. No similarity score threshold. |
| Metadata Filtering | **Missing:** `search_documents()` accepts no `where` filter despite storing `{"skill": ...}`. |
| Retrieval Strategy | **Naive Single-Step:** No hybrid search (dense+sparse), no reranking, no query decomposition, no LangGraph agentic routing. |
| LLM Integration | **Groq Direct SDK:** Split models (`groq/compound` vs `openai/gpt-oss-20b`), no streaming, no fallback/circuit breaker. |
| Prompt Templates | **Inline f-strings:** Scope guard exists in `career_assistant.py`; anti-fabrication JSON contract exists in `cv_tailor.py`. |
| Source Citations | **Missing** in RAG endpoints (`rag_service.py`, `career_assistant.py`). |
| Hallucination Prevention | **Implemented only in `cv_tailor.py`** (`filter_skills`, `enforce_provenance`). Absent in RAG Q&A. |
| RAG Evaluation | **Missing:** No retrieval/faithfulness evaluation framework or golden test set. |
| Conversation Memory | **Missing:** Stateless single-turn endpoint only. |

---

## 7. Non-Destructive Verification Results [VERIFIED]

| Check | Command | Actual Observed Result |
| :--- | :--- | :--- |
| Tooling Versions | `python --version; node --version; npm --version` | Python `3.11.9`, Node `v24.14.0`, npm `11.9.0` |
| Python Syntax / Bytecode | `python -m compileall -q backend/app backend/alembic backend/test_security.py` | **Exited 0** (all Python files compile cleanly) |
| Backend Full Pytest | `cd backend; python -m pytest` | **5 collection errors** (`ModuleNotFoundError`: `docx`, `httpx`, `groq`, `fastapi`, `chromadb`) because no Python `venv` / dependencies are installed locally yet. Note: `backend/test_security.py` is wrongly named `test_*` and executes RAG calls on collection. |
| Backend Isolated Unit Test | `cd backend; python -m pytest app/tests/services/test_job_matching.py` | **1 passed in 0.04s** |
| Frontend Lint / Typecheck | `cd frontend; npm run lint` | **Failed (`'next' is not recognized`)** because `frontend/node_modules` is not installed locally yet (`Test-Path frontend\node_modules` = `False`). |
| Docker Compose Validation | `docker compose config --quiet` | **Exited 125** inside sandbox (`Access is denied` reading `C:\Users\lohar\.docker\config.json`; `--quiet` flag also unrecognized by top-level `docker`). |

---

## 8. Prioritized Gap & Risk Summary

1. **P0 Security:** Unauthenticated `POST /api/v1/jobs/`, unsafe `JWT_SECRET` fallback, ignored `ACCESS_TOKEN_EXPIRE_MINUTES`, unbounded/unsanitized PDF upload trusting `Content-Type`, no RBAC or tenant isolation, JWT in `localStorage`.
2. **P0 Reliability/Data:** `alembic` not in `requirements.txt` and `create_all` used at import time; `echo=True` on DB engine; `Job.required_skills` capped at `String(255)`; `Resume.created_at` typed as `Date`.
3. **P1 RAG Architecture:** Static 5-doc Chroma store with no chunking, no metadata filtering, no Qdrant/HNSW, no hybrid search or reranking, no LangGraph agentic routing, no citations, no conversation memory, and no RAG evaluation.
4. **P1 Product Scope:** Missing Student/Company/College/Admin portals, Learning Roadmap generator, AI Interview Prep, Industry Project Marketplace, and mobile navigation.
