# SkillBridge AI — Phase-Wise Implementation Roadmap

---

## Phase 0: Complete Repository Audit & Documentation (COMPLETE)
- Inspect entire codebase, blueprint PDF, and `Project Documentation/*.pdf`.
- Run safe non-destructive verification checks.
- Produce complete `docs/` architectural, security, RAG, database, API, UI, and testing blueprints.
- **Exit Criteria:** All 12 `docs/*.md` files reviewed and approved by project owner before Phase 1 coding starts.

---

## Phase 1: Foundation, Security Hardening & Database Migrations (COMPLETE)
**Goal:** Fix all P0 security/reliability vulnerabilities and establish multi-tenant RBAC + Alembic migrations without breaking existing endpoints.
- [x] Configure `backend/venv` (`alembic==1.20.1`) and `frontend/node_modules` (`npm ci`); update `.env.example`, `backend/.env.example`, `docker-compose.yml`, and `backend/Dockerfile`.
- [x] Fix `JWT_SECRET` startup validation, `ACCESS_TOKEN_EXPIRE_MINUTES` bug in `security.py`, SHA-256 pre-hashing for bcrypt, auth sliding-window rate limiter, CORS restrictions, and `echo=False` DB default.
- [x] Add `role` (`student`, `company`, `college`, `admin`), `approval_status`, `created_at`/`updated_at`, RBAC dependencies (`require_roles`), `/api/v1/admin/users/*` approval endpoints, and `app/cli.py create-admin`.
- [x] Secure `/api/v1/jobs/*` (company/admin write + ownership, authenticated reads) and harden PDF upload validation (extension, `%PDF-` signature, bounded size, UUID filenames, PyMuPDF parseability, `DELETE /resumes/{id}`).
- [x] Fix `6f3a3191fd44` SQLite batch migration, add `a1b2c3d4e5f6` Phase 1 migration, move startup init into FastAPI `lifespan`, and validate upgrade/downgrade roundtrips.
- [x] Centralize `ai_service.py` & `rag_service.py` config, remove fake AI fallbacks, switch `/assistant` to JSON body, consolidate `resume_analyzer.py` onto `skill_taxonomy.py`, stabilize ChromaDB lazy init + deduplication, fix mobile navbar, `"processed"` status casing, and add `/profile` UI.
- [x] **Verification:** 53/53 `pytest` passed, `next lint` passed, `tsc --noEmit` passed, `next build` passed, `docker compose config -q` exited `0`, live `uvicorn` smoke test passed.
- *Deferred to Phase 2+:* `HttpOnly` refresh cookies, Redis-backed rate limiting, Next.js 14 patch upgrade, live Postgres/Docker Compose runtime smoke test, and `LICENSE` decision.

---

## Phase 2: Data Model Expansion & Portal Foundations
**Goal:** Introduce core domain schemas and multi-portal UI shell.
- Create SQLAlchemy models + Alembic migrations for `organizations`, `student_profiles`, `company_profiles`, `college_cohorts`, `skills`, `resume_skills`, `job_applications`, `industry_projects`, `project_applications`, `learning_roadmaps`, `chat_sessions`, `chat_messages`, and `audit_logs`.
- Unify skill extraction around `skill_taxonomy.py` (expanding aliases and taxonomy management).
- Build responsive SaaS AppShell layout (sidebar + mobile drawer + role-aware navigation) and dedicated route groups:
  - `/student/*` (Dashboard, Resumes, Market Scan, CV Builder, Roadmaps, Interview Prep, Projects, Assistant)
  - `/company/*` (Dashboard, Jobs, Candidate Matching, Industry Projects)
  - `/college/*` (Dashboard, Cohorts, Skill Gap Analytics, Institutional KB)
  - `/admin/*` (Users/Orgs, Knowledge Base, RAG Eval, Audit Logs)

---

## Phase 3: Qdrant Vector DB & Hybrid Retrieval Infrastructure
**Goal:** Replace embedded ChromaDB with production Qdrant vector search, chunking, metadata filtering, hybrid search, and reranking.
- Add `qdrant` service to `docker-compose.yml` + `redis`.
- Implement document ingestion pipeline: section-aware resume chunker, JD chunker, knowledge/resource chunker with deterministic chunk IDs and rich metadata (`tenant_id`, `owner_id`, `doc_type`, `visibility`, `skill_tags`, `source_title`, `source_url`).
- Configure Qdrant collections with tuned HNSW parameters (`m`, `ef_construct`) and payload indexes on `tenant_id`, `doc_type`, `visibility`, `skill_tags`.
- Implement dense embeddings + sparse BM25/SPLADE vectors for Qdrant Hybrid Search (Reciprocal Rank Fusion) + Cross-Encoder Reranking.
- Migrate the 5 static documents + expand curated career, learning, and interview knowledge base.

---

## Phase 4: Agentic RAG with LangGraph, Memory & Citations
**Goal:** Build source-grounded, multi-turn Agentic RAG workflows.
- Implement LangGraph state graph for Career & Placement Assistant:
  - Query classification & scope guardrail node.
  - Multi-source retrieval node (user resume chunks + target job chunks + live market stats + curated knowledge base with strict tenant/owner filters).
  - Grader/reranker node checking context sufficiency (triggers query rewrite if sparse).
  - Grounded generator node emitting inline citations (`[src:chunk_id]`) and returning structured `citations[]` array.
- Persist conversation memory (`chat_sessions`, `chat_messages` in Postgres + LangGraph checkpointer).
- Build **Personalized Learning Roadmap** generator (persisted milestones grounded in `market_intelligence` + Qdrant learning resources).
- Build **AI Interview Preparation** agent (stateful mock interview loop with technical/behavioral rounds, adaptive follow-ups, and rubric scoring).

---

## Phase 5: Industry-Academia Portals & Marketplace Completion
**Goal:** Deliver end-to-end Company, College, and Admin workflows.
- **Company Portal:** Job & project CRUD, hybrid candidate ranking with explainable skill/project evidence, applicant status workflows.
- **College & Placement Portal:** Cohort CSV/invite onboarding, batch skill-gap heatmaps vs. market demand, placement readiness dashboard, tenant-isolated institutional placement KB upload.
- **Industry Project Marketplace:** Project listings, student team/individual applications, milestone submissions, company verification badges.
- **Admin Dashboard:** Tenant approval, user/role management, Qdrant re-indexing triggers, audit log viewer.

---

## Phase 6: RAG Evaluation, Performance, CI/CD & Production Hardening
**Goal:** Verify quality, security, and operational readiness.
- Build automated RAG evaluation suite (golden QA/retrieval dataset measuring Context Precision, Context Recall, Faithfulness, Answer Relevancy, Citation Accuracy, and Refusal Accuracy).
- Add Redis rate limiting, structured JSON logging, Prometheus metrics / health probes (`/api/v1/health/ready` checking Postgres, Qdrant, Redis).
- Add GitHub Actions CI/CD (lint, typecheck, pytest, Docker build, security scan with Bandit/pip-audit/npm-audit).
- Execute end-to-end Playwright/API integration suite and load testing before production release.
