# SkillBridge AI — Current & Proposed Architecture

---

## 1. Current Architecture (Post-Phase 2.1 Stabilized Baseline) [VERIFIED]

The current codebase implements a 3-container architecture (`frontend`, `backend`, `db`) with multi-tenant organization isolation, role-based portals (`/student/*`, `/company/*`, `/college/*`, `/admin/*`), Alembic migrations (`160c70af89be` head), local validated file storage, and a stabilized lazy-initialized ChromaDB store inside the backend container.

```mermaid
flowchart LR
    U["User Browser"] --> FE["Next.js 14 Frontend (:3000)\n4 Role Portals + Phase 1 Views"]
    FE -->|REST JSON + Bearer JWT| BE["FastAPI Backend (:8000)\nRBAC + Tenant Isolation + Rate Limiter"]
    BE -->|SQLAlchemy 2.0 + Alembic| DB[("PostgreSQL 16 / SQLite")]
    BE -->|Lazy PersistentClient| CH[("ChromaDB\nDeduplicated 5-doc KB")]
    BE -->|UUID File I/O| FS["Local Disk\nstorage/resumes & serpapi_cache"]
    BE -->|HTTPS| GROQ["Groq API\nConfig-pinned Model"]
    BE -->|HTTPS| SERP["SerpApi\nGoogle Jobs & Trends"]
```

### Current Module Boundaries
- **API Layer (`backend/app/api/v1/`):** `auth`, `users`, `admin`, `organizations`, `college`, `company`, `students`, `resumes`, `jobs`, `market`, `cv`, `health`.
- **Service Layer (`backend/app/services/`):** Auth (RBAC + approval), user, validated resume parsing/analysis (`skill_taxonomy.py`), job matching/analysis, career assistant, AI advice, RAG service, lazy vector store, market intelligence, SerpApi client, CV tailor, CV renderer.
- **Data Layer (`backend/app/models/`, `repositories/`, `alembic/`):** Alembic-managed ORM models (`User`, `Resume`, `Job`, `Organization`, `Membership`, `CollegeCohort`, `Department`), synchronous SQLAlchemy sessions (`echo=False` by default).
- **Frontend (`frontend/app/`):** 35 compiled Next.js App Router build routes covering Phase 1 core pages (`/`, `/login`, `/register`, `/dashboard`, `/resumes`, `/jobs`, `/jobs/[id]`, `/market`, `/cv-builder`, `/profile`) and dedicated `/student/*`, `/company/*`, `/college/*`, `/admin/*` portals.

### Remaining Architectural Gaps (Targeted in Phases 3–6)
1. Embedded ChromaDB remains single-node without chunking, hybrid search, reranking, or Qdrant HNSW (Phase 3).
2. No LangGraph agentic orchestration, persistent conversation memory (`chat_sessions`), inline citations, persisted learning roadmaps, or mock interview sessions yet (Phase 4).
3. Consent-gated Talent Discovery and Industry Project Marketplace belong to Phase 5.
4. In-memory auth rate limiter is single-worker only (Redis backing in Phase 3/6).

---

## 2. Proposed Target Architecture [PROPOSED]

The target architecture preserves FastAPI, Next.js App Router, PostgreSQL, Groq (behind an LLM provider interface), and SerpApi while upgrading the vector/RAG layer to **Qdrant + LangGraph + Hybrid Search + Cross-Encoder Reranking**, adding **Redis** for caching/rate-limiting/async queues, and introducing **4 role-scoped portals**.

```mermaid
flowchart TB
    subgraph Clients["Client Layer (Next.js App Router)"]
        SP["Student Portal"]
        CP["Company Portal"]
        CLP["College & Placement Portal"]
        AP["Admin Dashboard"]
    end

    Clients -->|HTTPS + Auth| GW["FastAPI API Gateway\nRBAC, Tenant Guard, Rate Limiter"]

    subgraph Core["Application Services"]
        AUTH["Auth & Tenant Service\nJWT + Refresh + RBAC"]
        CORE_SVC["Core Domain Services\nResumes, Jobs, Projects, Roadmaps"]
        MKT["Market Intelligence\nSerpApi + Taxonomy Engine"]
        CV["ATS CV Engine\nTailor + Provenance + PDF/DOCX"]
    end

    subgraph AgenticRAG["Agentic RAG Pipeline (LangGraph)"]
        ROUTER["Intent & Access Router"]
        HYBRID["Hybrid Retriever\nDense + Sparse BM25/SPLADE"]
        RERANK["Cross-Encoder Reranker"]
        GEN["Grounded Generator\nCitations + Guardrails"]
        EVAL["RAG Evaluation Runner\nFaithfulness & Retrieval Metrics"]
    end

    GW --> Core
    GW --> AgenticRAG

    Core --> PG[("PostgreSQL 16\nAlembic Migrations")]
    Core --> REDIS[("Redis\nCache, Rate Limit, Task Queue")]
    Core --> OBJ["Object / Volume Storage\nValidated Resumes & Exports"]
    AgenticRAG --> QDRANT[("Qdrant Vector DB\nHNSW + Payload Tenant Filters")]
    AgenticRAG --> PG
    AgenticRAG --> LLM["LLM Gateway\nGroq / Configurable Provider"]
    MKT --> SERP["SerpApi\nGoogle Jobs & Trends"]
```

---

## 3. Key Architectural Decisions (ADRs)

| ID | Decision | Rationale |
| :--- | :--- | :--- |
| **ADR-001** | **Preserve FastAPI + Next.js + PostgreSQL + SQLAlchemy 2.0** | Working foundation with clean separation of routers, schemas, services, and repositories. Zero justification to rewrite the core stack. |
| **ADR-002** | **Migrate Vector Store from embedded ChromaDB to Qdrant (Docker service)** | Supports dedicated HNSW tuning, native dense+sparse hybrid vectors, strict pre-filtered multi-tenant payload indexing (`tenant_id`, `visibility`, `doc_type`), and independent scaling. |
| **ADR-003** | **Orchestrate Multi-Step AI Workflows with LangGraph** | Enables stateful multi-turn memory, conditional tool routing (Resume vs. Job vs. Market vs. Knowledge Base), self-check/citation grading, and interview state machines. |
| **ADR-004** | **Unify Skill Extraction under `skill_taxonomy.py` + Semantic Augmentation** | Eliminates divergence between the 21-skill list (`resume_analyzer.py`) and 55-skill taxonomy (`skill_taxonomy.py`), while retaining deterministic provenance checks in `cv_tailor.py`. |
| **ADR-005** | **Enforce Alembic as Single Schema Authority** | Removes `Base.metadata.create_all()` from app import path; guarantees reproducible migrations across SQLite/Postgres dev and Docker production. |
| **ADR-006** | **Preserve SerpApi Market Intelligence & Provenance-Verified CV Builder** | Both modules are differentiated, working, and tested; they integrate directly into Student Portal and Learning Roadmap generation. |

---

## 4. Docker Deployment Topology [PROPOSED]

`docker-compose.yml` will orchestrate:
1. `db` (`postgres:16-alpine`) — primary relational store.
2. `qdrant` (`qdrant/qdrant`) — vector store with persistent volume `qdrant_data`.
3. `redis` (`redis:7-alpine`) — rate limiting, SerpApi/embedding cache, and background worker broker.
4. `backend` (FastAPI + Alembic entrypoint + LangGraph/Qdrant client).
5. `worker` (optional background ingestion/evaluation worker sharing backend image).
6. `frontend` (Next.js standalone production server).
