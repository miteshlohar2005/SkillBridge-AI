# SkillBridge AI — Project Memory, Decisions & Task Tracker

**Last Updated:** 2026-12-15
**Current Phase:** **Phase 2 & Phase 2.1 Stabilization — COMPLETE**; ready for Phase 3 (Qdrant Hybrid Search & Reranking) upon user instruction.

---

## 1. Project Context Summary
- **Origin:** Built on `AI Career Intelligence Platform` (original docs by Akshay Mohan) and `SkillRadar` (SerpApi India Hackathon 2026 submission).
- **Target Transformation:** **SkillBridge AI — Industry-Academia Intelligence Platform** with multi-tenant RBAC, Qdrant Hybrid RAG + Reranking + LangGraph Agentic RAG, RAG evaluation, Learning Roadmaps, Interview Prep, and Industry Project Marketplace.
- **Active Workspace:** `c:\Users\lohar\Desktop\SkillBridge AI`
- **Git Remote:** `https://github.com/miteshlohar2005/SkillBridge-AI.git`

---

## 2. Key Decisions Locked Through Phase 2.1
1. Keep **FastAPI + SQLAlchemy 2.0 + PostgreSQL 16 + Next.js 14/React 18 + Tailwind CSS** as core web stack.
2. Preserve working **SerpApi Market Intelligence** (`market_intelligence.py`) and **Provenance-Guarded ATS CV Builder** (`cv_tailor.py`, `cv_render.py`).
3. **Fail-fast `JWT_SECRET` validation** (`>= 32` chars, no placeholder defaults) + SHA-256 pre-hashing for bcrypt (`$sha256-bcrypt$`).
4. **RBAC & Multi-Tenant Foundation:** 4 roles (`student`, `company`, `college`, `admin`) with organization/cohort/department models (`001_phase2_organizations`, `160c70af89be`), server-side org tenant isolation on `/college/*` and `/company/*`, and strict `me` ownership on `/students/me/*`.
5. **UI Kit Contract Standardization (`frontend/components/ui.tsx`):** Semantic `TableHead`/`TableBody` (`HTMLTableSectionElement`), `TableHeaderCell`, `ButtonLink` for Next.js navigation, non-interactive `Badge` tones/variants, and `RequireAuth allowedRoles` guards.
6. **Future-Phase Boundaries Preserved:** Persistent AI conversation history, citation-emitting LangGraph RAG, AI interview loops, and persisted Learning Roadmaps remain scoped to **Phase 4**; consent-gated Talent Discovery and Marketplace belong to **Phase 5**; no fabricated API calls or mock AI responses exist.

---

## 3. Completed Work
- [x] **Phase 0:** Full repository audit, baseline checks, and 12 `docs/*.md` specifications.
- [x] **Phase 1:** Environment setup, JWT/bcrypt/CORS/rate-limit security hardening, RBAC foundation, secure PDF resume upload, Alembic migration cleanup, and ChromaDB RAG stabilization (53/53 `pytest`).
- [x] **Phase 2 & 2.1 Stabilization:**
  - Repaired `Organization` models (`server_default=text("CURRENT_TIMESTAMP")`), schemas (`datetime | None`), and `organizations.py` router imports/types.
  - Implemented and secured `/api/v1/admin/*`, `/api/v1/college/*`, `/api/v1/company/*`, and `/api/v1/students/me/*` endpoints with tenant isolation and RBAC.
  - Resolved all 143 baseline TypeScript errors down to `0`, repaired `frontend/components/ui.tsx`, reconciled all 18 missing API exports in `frontend/lib/api.ts`, and aligned all 23 portal routes across Admin, College, Company, and Student portals.
  - Added `backend/app/tests/test_phase2_portals_and_orgs.py` (5 regression tests).
  - Verified `2/2` `test_migrations.py`, `58/58` full `pytest`, `0` ESLint errors, `0` TypeScript errors, `npm run build` across `35` routes, live `uvicorn` runtime smoke + E2E portal payload isolation checks, and live Next.js standalone `31` routes returning HTTP `200`.

---

## 4. Pending Tasks (Phase 3+ Backlog)
- [ ] **Phase 3:** Qdrant (HNSW + hybrid dense/sparse + payload tenant filtering) + Redis + chunking + cross-encoder reranking.
- [ ] **Phase 4:** LangGraph Agentic RAG, persistent memory (`chat_sessions`/`chat_messages`), inline citations, Learning Roadmap generator, AI Mock Interviews, and persisted Notification Preferences.
- [ ] **Phase 5:** Consent-gated Company Talent Discovery, Industry Project Marketplace, and expanded College placement analytics.
- [ ] **Phase 6:** RAGAS/golden-set evaluation suite, observability, Playwright E2E suite, CI/CD, and `next@14` security patch upgrade.

---

## 5. Remaining Limitations & Open Items
1. **Browser DevTools Session:** `chrome_devtools` MCP was unavailable (Chrome remote debugging inactive on host) and Playwright/Selenium are not installed; client-side browser DOM/console verification should be run before production release.
2. **External APIs & Live PostgreSQL:** Live `GROQ_API_KEY`, `SERPAPI_KEY`, and PostgreSQL 16 Docker container tests remain unverified without runtime credentials/containers.
3. **Cold ChromaDB Model Cache:** First online boot without cached `~/.cache/chroma/onnx_models` downloads ~79.3 MB synchronously in `lifespan`; resolved by Phase 3 Qdrant architecture.
4. **License & Security Audit:** Repository has no root `LICENSE` file yet, and `next@14.2.15` should be upgraded in a dedicated maintenance step.
