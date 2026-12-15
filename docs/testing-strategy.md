# SkillBridge AI — Testing & RAG Evaluation Strategy

---

## 1. Current Testing Baseline [VERIFIED in Phase 2.1]

| Test Suite / Check | Coverage & Verified Status |
| :--- | :--- |
| [test_job_matching.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/tests/services/test_job_matching.py) | Deterministic skill-overlap job matching (1 test). **Passed**. |
| [test_cv_tailor.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/tests/services/test_cv_tailor.py) | Provenance guards, skill filtering, PDF/DOCX render, Groq rate-limit/fallback mocking (18 tests). **Passed**. |
| [test_market_intelligence.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/tests/services/test_market_intelligence.py) | Skill taxonomy aliases, gap ranking, Google Trends momentum (10 tests). **Passed**. |
| [test_ai_service.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/tests/test_ai_service.py) | Groq config requirement & upstream error mapping (3 tests). **Passed**. |
| [test_auth_register.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/tests/test_auth_register.py) | Registration, long-password SHA-256 pre-hashing, duplicate email rejection (4 tests). **Passed**. |
| [test_migrations.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/tests/test_migrations.py) | Isolated Alembic upgrade/downgrade roundtrip + data preservation across Phase 1 & Phase 2 revisions (2 tests). **Passed**. |
| [test_rag_stabilization.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/tests/test_rag_stabilization.py) | ChromaDB duplicate-ingestion guard, graceful vector-store failure, JSON-body `/assistant`, non-fabricated AI refusal (4 tests). **Passed**. |
| [test_resume_upload_security.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/tests/test_resume_upload_security.py) | `%PDF-` signature validation, spoofed Content-Type rejection, upload size cap, ownership & RBAC (4 tests). **Passed**. |
| [test_security_auth_rbac.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/tests/test_security_auth_rbac.py) | JWT secret hardening, expiration claims, anti-self-admin registration, approval checks, job RBAC, rate limiting (6 tests). **Passed**. |
| [test_phase2_portals_and_orgs.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/tests/test_phase2_portals_and_orgs.py) | Admin stats/users/orgs RBAC (no password leaks), Organization CRUD/membership isolation, strict College A vs B tenant isolation, Company job ownership/isolation, Student portal profile/skills/matches/gap endpoints (5 tests). **Passed**. |
| **Total Backend (`pytest`)** | **58 passed, 1 Starlette deprecation warning** (`HTTP_413_REQUEST_ENTITY_TOO_LARGE`). |
| **Frontend Static & Build Checks** | `npm run lint` (`0` warnings/errors), `tsc --noEmit` (`0` errors), `npm run build` (`35` routes built, exit `0`). |
| **Live Runtime Smoke Checks** | Disposable `uvicorn` + Alembic DB verified health/logins/portal JSON responses/tenant isolation/`401`/`403`; live `node .next/standalone/server.js` returned HTTP `200` on `31` routes. Interactive Chrome DOM/Playwright tests remain pending host DevTools / Playwright availability. |

---

## 2. Target Testing Pyramid [PROPOSED]

### 2.1 Unit Tests (`pytest` + Vitest/Jest)
- **Backend Services:** Skill taxonomy normalization, chunking boundary conditions, RRF fusion & reranker thresholding, provenance guards (`cv_tailor.py`), roadmap scheduling, and JWT/RBAC helpers.
- **Frontend Components:** Auth state transitions, `ApiError` handling, Citation pill rendering, ATS diff badges, mobile drawer toggle.

### 2.2 Integration Tests (Isolated Ephemeral Test DB + Qdrant Test Collection)
- Replace live-DB `TestClient(app)` tests with isolated transaction-rolled-back SQLite/Postgres test fixtures (`conftest.py`).
- **Security & RBAC Matrix Tests (Mandatory):**
  - Unauthenticated `POST /api/v1/jobs/` returns `401`.
  - `student` calling company/college/admin endpoints returns `403`.
  - Company A attempting to read/edit Company B's jobs or private applicants returns `403`/`404`.
  - Cross-tenant Qdrant query test confirming User A's resume chunks or College A's private docs **never** appear in User B / College B retrieval results.
  - Malicious upload tests: fake `Content-Type: application/pdf` with `.exe`/HTML payload, path traversal filename `../../evil.pdf`, oversized file, and corrupt PDF.
- **Alembic Migration Tests:** Run `alembic upgrade head`, `alembic downgrade base`, `alembic upgrade head` in CI against PostgreSQL 16.

### 2.3 End-to-End Tests (Playwright)
- Student flow: Register -> Upload Resume -> Run Market Scan -> Generate Learning Roadmap -> Tailor CV & Download PDF/DOCX -> Multi-turn Assistant with Citations.
- Company flow: Login -> Post Job -> View Ranked Candidates -> Create Industry Project.
- College flow: Login -> View Cohort Skill-Gap Analytics -> Upload Institutional Guide.
- Responsive viewport checks (`375x812` mobile & `1280x800` desktop).

### 2.4 RAG Evaluation Plan (Offline & CI Regression Gate)
Maintain a versioned golden evaluation dataset (`backend/eval/golden_rag_dataset.json`, >= 50 cases across career Q&A, resume-job gap queries, interview prep, and out-of-scope adversarial prompts):

| Metric | Target Gate | Purpose |
| :--- | :---: | :--- |
| **Context Recall@5** | >= 0.85 | Ensures hybrid Qdrant + reranker surfaces required ground-truth chunks |
| **Context Precision@5** | >= 0.75 | Measures signal-to-noise ratio in top retrieved chunks |
| **Faithfulness** | >= 0.90 | Verifies generated claims are supported by retrieved context / resume |
| **Citation Accuracy** | >= 0.95 | Every `[C#]` tag maps to a valid retrieved chunk supporting the sentence |
| **Out-of-Scope Refusal Rate** | 100% | Non-career / prompt-injection queries trigger strict refusal |
| **Cross-Tenant Leakage** | 0% | Zero unauthorized private/tenant chunks retrieved |
