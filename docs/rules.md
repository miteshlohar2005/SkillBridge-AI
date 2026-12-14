# SkillBridge AI — Development Standards & Security Rules

All contributors and coding agents working on Phase 1+ must follow these mandatory rules.

---

## 1. Engineering & Architectural Rules

1. **Preserve Working Functionality:** Do not break existing endpoints (`/api/v1/auth/*`, `/users/me`, `/resumes/*`, `/jobs/*`, `/market/scan`, `/cv/*`) or remove provenance guards in `cv_tailor.py`.
2. **Incremental Evolution Over Rewrites:** Extend existing routers, services, and repositories cleanly rather than rewriting working subsystems from scratch.
3. **Single Source of Truth for Config:** All environment variables must be read in `app/core/config.py` (never scatter `os.getenv()` across service files like `ai_service.py` currently does).
4. **Unified Skill Taxonomy:** Consolidate skill extraction on an extensible canonical taxonomy rather than duplicating hardcoded skill lists.
5. **Schema Migrations Only via Alembic:** Every model change requires an Alembic migration script; `alembic` must be listed in `backend/requirements.txt` and `env.py` must import all models. Remove `create_all()` from module import scope.
6. **No Mock AI Responses in Production:** Never stub LLM, embedding, or retrieval outputs with fake/hardcoded AI answers in runtime services. If an upstream provider is unconfigured or unavailable, fail explicitly with structured HTTP errors (`503`/`502`/`429`) and clear user messaging.
7. **No Fabricated Verification:** Never claim tests, builds, or evaluations passed unless actually executed after the final edit with observed output.
8. **Attribution & Licensing Integrity:** Preserve original attribution (`AI Career Intelligence Platform` / `Akshay Mohan`, `SkillRadar` hackathon contributors) and maintain a valid `LICENSE` file.

---

## 2. Backend Coding Standards (Python / FastAPI)

- **Python Version:** Python 3.12 (matching `backend/Dockerfile`), type-annotated (`from __future__ import annotations` or PEP 604 unions `X | None`).
- **Layering:**
  - `api/v1/`: HTTP transport, request validation, auth/RBAC dependencies, HTTP status mapping. No raw SQL or LLM prompts in routers.
  - `services/`: Business logic, RAG pipelines, external API orchestration.
  - `repositories/`: SQLAlchemy 2.0 queries with mandatory `tenant_id` / `owner_id` scoping.
  - `schemas/`: Strict Pydantic v2 request/response models (explicit `min_length`, `max_length`, `Field` constraints).
- **Database Safety:**
  - Disable `echo=True` in production (`echo=DEBUG` only when explicitly enabled).
  - Never interpolate user input into SQL strings; use SQLAlchemy parameterized expressions.
  - Always use timezone-aware UTC timestamps (`DateTime(timezone=True)`).
- **Async & File I/O:**
  - Validate uploaded files by extension, `Content-Type`, magic bytes (`%PDF-` / ZIP PK header for DOCX), and max byte size before persisting.
  - Sanitize filenames via `Path(filename).name` and store using UUID keys; never trust raw client filenames in filesystem paths.

---

## 3. Frontend Coding Standards (Next.js / TypeScript)

- **Framework:** Next.js App Router with TypeScript `strict: true`.
- **Navigation & Routing:** Always use `next/link` (`<Link>`) for internal navigation (fix `<a href="/resumes">` in `jobs/[id]/page.tsx`). Ensure responsive navigation works on `< 640px` mobile viewports.
- **Error Handling:** Every `fetch` / `api.*` call—including `useEffect` initial loads—must handle rejections cleanly and surface user-friendly UI alerts (no silent unhandled rejections).
- **State Hygiene:** Reset derived analysis/chat state when switching selected resumes, jobs, or tenants.
- **XSS Prevention:** Never use `dangerouslySetInnerHTML` for LLM output or resume text; render Markdown strictly through sanitized `react-markdown` without raw HTML plugins.

---

## 4. Security & Secrets Rules

1. **Zero Hardcoded Secrets:** Never commit API keys (`GROQ_API_KEY`, `SERPAPI_KEY`, `OPENAI_API_KEY`), DB credentials, or production `JWT_SECRET` values. Startup must fail fast in non-dev environments if `JWT_SECRET` is missing or equals `"dev-secret-key"`.
2. **Deny-by-Default Authorization:** Every state-changing or tenant-scoped endpoint must declare explicit auth + role dependencies (`Depends(require_roles(...))`).
3. **Vector Store Multi-Tenancy:** Every Qdrant search over private documents (resumes, institutional guides, chat logs) MUST attach mandatory payload filters (`tenant_id`, `owner_id`, `visibility`). Never allow cross-tenant retrieval leakage.
4. **Prompt Injection & Data Boundary Defense:** Treat resume text, job descriptions, and external web postings as untrusted input—delimit them clearly in prompts and enforce deterministic post-generation checks where applicable.
5. **No Secret Leakage in Logs:** Never log JWT tokens, passwords, raw `Authorization` headers, or full API keys.
