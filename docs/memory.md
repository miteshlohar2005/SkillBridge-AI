# SkillBridge AI — Project Memory, Decisions & Task Tracker

**Last Updated:** 2026-12-14  
**Current Phase:** Phase 1 (Setup, Security Hardening, RBAC Foundation, Migrations, Bug Fixes) — **COMPLETE**; ready for Phase 2 upon user review.

---

## 1. Project Context Summary
- **Origin:** Built on `AI Career Intelligence Platform` (original docs by Akshay Mohan) and `SkillRadar` (SerpApi India Hackathon 2026 submission).
- **Target Transformation:** **SkillBridge AI — Industry-Academia Intelligence Platform** with multi-tenant RBAC, Qdrant Hybrid RAG + Reranking + LangGraph Agentic RAG, RAG evaluation, Learning Roadmaps, Interview Prep, and Industry Project Marketplace.
- **Active Workspace:** `c:\Users\lohar\Desktop\SkillBridge AI`
- **Git Remote:** `https://github.com/miteshlohar2005/SkillBridge-AI.git` (local `main` at `10d5765`, `[origin/main: ahead 1, behind 1]` prior to Phase 1 uncommitted edits).

---

## 2. Key Decisions Locked Through Phase 1
1. Keep **FastAPI + SQLAlchemy 2.0 + PostgreSQL 16 + Next.js 14/React 18 + Tailwind CSS** as core web stack.
2. Preserve working **SerpApi Market Intelligence** (`market_intelligence.py`) and **Provenance-Guarded ATS CV Builder** (`cv_tailor.py`, `cv_render.py`).
3. **Fail-fast `JWT_SECRET` validation** (`>= 32` chars, no placeholder defaults) + SHA-256 pre-hashing for bcrypt (`$sha256-bcrypt$`) preserving arbitrary-length passwords and legacy hash verification.
4. **RBAC Foundation:** 4 roles (`student`, `company`, `college`, `admin`). `admin` self-registration forbidden (`403`); `company`/`college` start `pending`/`is_active=False` until admin approval; admin provisioned via `python -m app.cli create-admin`.
5. **Alembic Migrations:** Single schema authority (`alembic==1.20.1`, `render_as_batch=True` across SQLite & Postgres); removed import-time `create_all()` and `load_career_knowledge()` from `app/main.py` into FastAPI `lifespan`.
6. **ChromaDB Preserved for Phase 1:** Lazy initialization, duplicate-ingestion guard, graceful `VectorStoreError` handling; Qdrant migration remains scoped for Phase 3.

---

## 3. Completed Work
- [x] **Phase 0:** Full repository audit, non-destructive baseline checks, and 12 `docs/*.md` specification files.
- [x] **Phase 1:**
  - Created `backend/venv` (`alembic==1.20.1` + pinned `requirements.txt`) and installed `frontend/node_modules` via `npm ci`.
  - Hardened `config.py`, `security.py`, `rate_limit.py`, `main.py` CORS/lifespan/exception handling, and `database.py` (`echo` off by default).
  - Implemented RBAC (`UserRole`, `ApprovalStatus`, `require_roles`, `/api/v1/admin/users/*`, `app/cli.py`), secured `/api/v1/jobs/*`, `/resumes/*`, `/market/*`, `/cv/*`.
  - Hardened PDF resume upload (extension + `%PDF-` signature + bounded read + UUID storage + parseability + `DELETE /resumes/{id}`).
  - Fixed `6f3a3191fd44` SQLite batch compatibility, added migration `a1b2c3d4e5f6`, validated upgrade/downgrade roundtrip and data preservation.
  - Fixed resume `"processed"` casing, mobile navbar drawer, centralized LLM config, JSON body for `/assistant`, unified 55-skill extractor, added `/profile` page, and stabilized ChromaDB RAG.
  - Verified 53/53 backend pytest tests, frontend `lint`, `tsc --noEmit`, `next build`, live uvicorn API smoke test, and `docker compose config -q`.

---

## 4. Pending Tasks (Phase 2+ Backlog)
- [ ] **Phase 2:** Full multi-tenant schema (`organizations`, `student_profiles`, `company_profiles`, `college_cohorts`, `projects`, `roadmaps`, `chat_sessions`, `audit_logs`) + 4 dedicated role portals.
- [ ] **Phase 3:** Qdrant (HNSW + hybrid dense/sparse + payload tenant filtering) + Redis + chunking + cross-encoder reranking.
- [ ] **Phase 4:** LangGraph Agentic RAG, persistent memory, inline citations, Learning Roadmap generator, AI Mock Interviews.
- [ ] **Phase 5:** Company, College/Placement, Project Marketplace, and Admin Dashboard workflows.
- [ ] **Phase 6:** RAGAS/golden-set evaluation suite, observability, CI/CD, E2E tests, and `next@14` security patch upgrade.

---

## 5. Open Questions / Remaining Items
1. **External APIs:** Live Groq (`GROQ_API_KEY`) and SerpApi (`SERPAPI_KEY`) calls remain unverified until runtime credentials are supplied.
2. **PostgreSQL Live Migration:** Alembic migrations were verified end-to-end on disposable SQLite databases; live PostgreSQL 16 execution awaits Docker/Postgres runtime with credentials.
3. **Frontend Security Upgrade:** `npm ci` flagged `next@14.2.15` vulnerability advisory (`npm audit`: 18 vulnerabilities); schedule Next.js patch upgrade in Phase 2/6.
4. **License & Git Sync:** Repository still has no `LICENSE` file, and local `main` is diverged (`ahead 1, behind 1` vs `origin/main`).
