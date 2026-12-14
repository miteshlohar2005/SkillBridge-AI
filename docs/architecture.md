# SkillBridge AI — Current & Proposed Architecture

---

## 1. Current Architecture [VERIFIED]

The existing codebase implements a monolithic 3-container architecture (`frontend`, `backend`, `db`) with local file storage and an embedded ChromaDB store inside the backend container.

```mermaid
flowchart LR
    U["User Browser"] --> FE["Next.js 14 Frontend (:3000)\nlocalStorage JWT"]
    FE -->|REST JSON| BE["FastAPI Backend (:8000)"]
    BE -->|SQLAlchemy ORM| DB[("PostgreSQL 16 / SQLite")]
    BE -->|PersistentClient ./chroma_db| CH[("ChromaDB\n5 static docs")]
    BE -->|File I/O| FS["Local Disk\nstorage/resumes & serpapi_cache"]
    BE -->|HTTPS| GROQ["Groq API\ngroq/compound & gpt-oss-20b"]
    BE -->|HTTPS| SERP["SerpApi\nGoogle Jobs & Trends"]
```

### Current Module Boundaries
- **API Layer (`backend/app/api/v1/`):** `auth`, `users`, `resumes`, `jobs`, `market`, `cv`, `health`.
- **Service Layer (`backend/app/services/`):** Auth, user, resume parsing/analysis, job matching/analysis, career assistant, AI advice, RAG service, vector store, market intelligence, SerpApi client, CV tailor, CV renderer.
- **Data Layer (`backend/app/models/`, `repositories/`):** 3 ORM models (`User`, `Resume`, `Job`), synchronous SQLAlchemy sessions.
- **Frontend (`frontend/app/`):** 8 App Router pages (`/`, `/login`, `/register`, `/dashboard`, `/resumes`, `/jobs`, `/jobs/[id]`, `/market`, `/cv-builder`).

### Architectural Limitations Identified
1. No RBAC or multi-tenant isolation in DB, API, or Vector Store.
2. Synchronous startup coupling (`create_db_tables()`, `load_career_knowledge()` at import time).
3. Embedded ChromaDB inside the API container prevents horizontal scaling and lacks hybrid search, HNSW tuning, and strict tenant payload filtering.
4. Dual skill-extraction logic (`resume_analyzer.py` vs `skill_taxonomy.py`).
5. No persistent memory, learning roadmaps, interview prep, or project marketplace.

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
