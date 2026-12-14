# SkillBridge AI — Testing & RAG Evaluation Strategy

---

## 1. Current Testing Baseline [VERIFIED]

| Test File | Coverage & Status |
| :--- | :--- |
| [test_job_matching.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/tests/services/test_job_matching.py) | 1 unit test (`calculate_match`). **Passed** (`1 passed in 0.04s`). |
| [test_cv_tailor.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/tests/services/test_cv_tailor.py) | 16 unit tests covering `filter_skills`, `merge_keywords`, `keyword_coverage`, `enforce_provenance`, PDF/DOCX render, and Groq fallback/rate-limit mocking. Not runnable locally until `backend/requirements.txt` is installed. |
| [test_market_intelligence.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/tests/services/test_market_intelligence.py) | 11 unit tests covering `skill_taxonomy`, `rank_skill_gaps`, and Google Trends momentum. Not runnable locally until `httpx` is installed. |
| [test_ai_service.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/tests/test_ai_service.py) | 2 unit tests with monkeypatched Groq. |
| [test_auth_register.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/app/tests/test_auth_register.py) | 3 integration tests using `TestClient(app)` against live configured DB (no isolated test DB fixture!). |
| [backend/test_security.py](file:///c:/Users/lohar/Desktop/SkillBridge%20AI/backend/test_security.py) | **Misnamed manual script** (not a security test); triggers `load_career_knowledge()` + `generate_rag_answer()` at collection time. |
| **Frontend Tests** | **None.** No unit tests, component tests, or Playwright E2E tests exist. |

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
