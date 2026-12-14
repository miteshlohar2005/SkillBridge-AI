# SkillBridge AI — Project Memory, Decisions & Task Tracker

**Last Updated:** 2026-12-14  
**Current Phase:** Phase 0 (Repository Audit & Architecture Blueprint) — Complete, awaiting user review before Phase 1.

---

## 1. Project Context Summary
- **Origin:** Forked/initialized from `AI Career Intelligence Platform` (original docs by Akshay Mohan) and `SkillRadar` (SerpApi India Hackathon 2026 submission).
- **Target Transformation:** Evolve into **SkillBridge AI — Industry-Academia Intelligence Platform** with multi-tenant RBAC (Student, Company, College, Admin), Qdrant Hybrid RAG + Reranking + LangGraph Agentic RAG, RAG evaluation, Learning Roadmaps, Interview Prep, and Industry Project Marketplace.
- **Active Workspace:** `c:\Users\lohar\Desktop\SkillBridge AI`
- **Git Remote:** `https://github.com/miteshlohar2005/SkillBridge-AI.git` (local `main` at `8289523`, 1 commit behind `origin/main` at audit time).

---

## 2. Key Decisions Locked in Phase 0
1. Keep **FastAPI + SQLAlchemy 2.0 + PostgreSQL 16 + Next.js 14/React 18 + Tailwind CSS** as core web stack.
2. Preserve working **SerpApi Market Intelligence** (`market_intelligence.py`) and **Provenance-Guarded ATS CV Builder** (`cv_tailor.py`, `cv_render.py`).
3. Replace embedded **ChromaDB** (`vector_store.py`) with **Qdrant** (Docker service, HNSW indexing, payload filtering, hybrid dense+sparse search).
4. Introduce **LangGraph** for stateful Agentic RAG, conversation memory, learning roadmaps, and mock interviews.
5. Enforce **Alembic** migrations and remove `Base.metadata.create_all()` from app import path.
6. Enforce **strict security defaults** (fail-fast `JWT_SECRET`, RBAC, tenant isolation, validated uploads, no mock AI).

---

## 3. Completed Work
- [x] Full file-level inspection of `backend/`, `frontend/`, `docker-compose.yml`, `README.md`, `HACKATHON.md`, `AI_Career_Intelligence_Platform_Blueprint.pdf`, and all 10 PDFs in `Project Documentation/`.
- [x] Non-destructive verification checks (`compileall`, `pytest` collection & `test_job_matching.py`, `npm run lint`, `git log`).
- [x] Created all 12 Phase 0 documents in `docs/`.

---

## 4. Pending Tasks (Phase 1+ Backlog)
- [ ] **Phase 1:** Resolve license/attribution file; fix P0 security bugs (`POST /jobs/`, `JWT_SECRET`, `ACCESS_TOKEN_EXPIRE_MINUTES`, upload validation, `ai_service.py` model/env drift, `alembic` setup, mobile nav, `Processed` badge case).
- [ ] **Phase 2:** Add multi-tenant DB schema (`organizations`, `roles`, `projects`, `roadmaps`, `chat_sessions`, `audit_logs`) + unified skill taxonomy + 4-portal UI shell.
- [ ] **Phase 3:** Deploy Qdrant + Redis in Docker Compose; implement chunking, embedding, hybrid search, and cross-encoder reranking.
- [ ] **Phase 4:** Implement LangGraph Agentic RAG, persistent memory, source citations, Learning Roadmap generator, and AI Interview Prep.
- [ ] **Phase 5:** Complete Company, College/Placement, Project Marketplace, and Admin Dashboard workflows.
- [ ] **Phase 6:** Implement RAGAS/golden-set evaluation suite, observability, CI/CD, and E2E tests.

---

## 5. Open Questions / Blockers for User Review
1. **Local Environments:** Neither `backend/venv` nor `frontend/node_modules` is installed locally yet, so full backend pytest and frontend lint/build require dependency installation in Phase 1.
2. **Git Sync:** Local `main` is 1 commit behind `origin/main` (detected via `git status`). Clarify whether `origin/main` has updates to pull before Phase 1 edits.
3. **License Choice:** No `LICENSE` file exists in the repo. Confirm preferred license (e.g., MIT or Apache-2.0) and attribution wording for Akshay Mohan / SkillRadar.
4. **LLM & Embedding Providers:** Confirm whether runtime should remain Groq-primary (`openai/gpt-oss-20b` / Llama 3.3) with local HuggingFace `sentence-transformers` embeddings + cross-encoder reranker (zero external embedding API cost) or an API-based embedding provider.
