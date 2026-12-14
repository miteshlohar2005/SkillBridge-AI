# SkillBridge AI — RAG Pipeline Architecture

---

## 1. Current RAG Pipeline Audit [VERIFIED]

Inspection of `vector_store.py`, `career_knowledge.py`, `rag_service.py`, `career_assistant.py`, `resume_parser.py`, `resume_analyzer.py`, `job_analyzer.py`, and `cv_tailor.py` shows:

| Dimension | Verified Current Implementation | Gap |
| :--- | :--- | :--- |
| **Document Ingestion** | 5 hardcoded dicts in `career_knowledge.py` (`docker_1`, `fastapi_1`, `python_1`, `machine_learning_1`, `sql_1`) loaded at import time. | No dynamic ingestion for resumes, JDs, institutional placement docs, or learning guides. |
| **Resume Parsing** | `pymupdf` (`page.get_text()`) for PDF only; `lines[0]` assumed to be name. | No DOCX parser, no scanned-PDF handling, no section segmentation. |
| **JD Processing** | `job_analyzer.py` uses 21-skill regex; `market_intelligence.py` uses 55-skill `skill_taxonomy.py`. | Two disconnected extractors; no semantic JD parsing. |
| **Text Chunking** | None. Full text upserted as single doc. | Large documents lose retrieval granularity. |
| **Embedding Model** | ChromaDB default embedding function (implicit). | Unpinned model; no sparse vector support. |
| **Vector Database** | `chromadb.PersistentClient(path="./chroma_db")`. | Local embedded store, relative path, not scalable, no HNSW tuning. |
| **Similarity Search** | `collection.query(query_texts=[query], n_results=3)`. | Dense-only, no similarity score threshold, no `where` filter. |
| **Metadata Filtering** | Not used in `search_documents()`. | Cannot isolate tenants/users or filter by skill/doc type. |
| **Retrieval Strategy** | Single-shot dense Top-3. | No hybrid search, no reranking, no query rewriting. |
| **LLM Integration** | Direct `Groq` calls; `ai_service.py` uses `groq/compound` while others use `openai/gpt-oss-20b`. | Config drift, no streaming, no fallback/circuit-breaker. |
| **Prompt Templates** | Inline f-strings. `career_assistant.py` has scope refusal; `cv_tailor.py` has strict JSON contract. | No centralized versioned prompt registry. |
| **Source Citations** | None in `rag_service.py` / `career_assistant.py`. | Users cannot verify which source grounded an answer. |
| **Hallucination Guard** | Deterministic provenance checks exist **only** in `cv_tailor.py`. | Assistant relies solely on prompt text. |
| **RAG Evaluation** | None (`test_security.py` is a manual print script). | No quantitative faithfulness or retrieval metrics. |
| **Conversation Memory** | None (stateless single-turn query). | Cannot ask follow-up questions. |

---

## 2. Target Production RAG Architecture [PROPOSED]

### 2.1 Vector Database: Qdrant with HNSW + Hybrid Search
- **Collections:**
  1. `knowledge_chunks`: Curated career guides, learning resources, interview rubrics, and tenant-private college placement guides.
  2. `resume_chunks`: Section-chunked student resumes (strictly filtered by `owner_id` or consented `job_application` tenant).
  3. `job_chunks`: Chunked job descriptions and industry project briefs.
- **Indexing & Vector Configuration:**
  - **Dense Vector:** `384`-dim or `768`-dim (`BAAI/bge-small-en-v1.5` or `BAAI/bge-base-en-v1.5`) with Cosine distance and **HNSW** (`m=16`, `ef_construct=128`, `full_scan_threshold=10000`).
  - **Sparse Vector:** BM25 / SPLADE (`Qdrant/bm25` or `prithivida/Splade_PP_en_v1`) for exact keyword, framework, and acronym matching (e.g., `k8s`, `gRPC`, `FastAPI`, `RBAC`).
  - **Payload Indexes:** Keyword indexes on `tenant_id`, `owner_id`, `visibility` (`global` | `tenant` | `private`), `doc_type`, and `skill_tags` for zero-leakage pre-filtered HNSW traversal.

### 2.2 Ingestion & Chunking Pipeline
1. **Parse:** PDF via PyMuPDF (with layout/block ordering) + DOCX via `python-docx`.
2. **Section-Aware Chunking:** Split resumes by detected headings (`Summary`, `Experience`, `Projects`, `Education`, `Skills`) and JDs/guides with recursive token chunking (`400` tokens, `60` token overlap) preserving parent header context.
3. **Enrich Metadata:** Attach `doc_id`, `chunk_id`, `tenant_id`, `owner_id`, `visibility`, `doc_type`, `section`, `skill_tags` (from unified `skill_taxonomy`), `source_title`, `source_url`, `ingested_at`.
4. **Upsert Idempotently:** Deterministic UUIDv5 point IDs from `(doc_id, chunk_index)` + stale-chunk deletion on re-upload.

### 2.3 Hybrid Retrieval + Cross-Encoder Reranking
1. **Mandatory Security Pre-Filter:** Every Qdrant query injects `visibility == "global"` OR `(tenant_id == user.org_id AND visibility == "tenant")` OR `(owner_id == user.id)`.
2. **Hybrid Prefetch + RRF:** Query Qdrant with both dense and sparse vectors (`limit=20` each) fused via **Reciprocal Rank Fusion (RRF)**.
3. **Cross-Encoder Reranker:** Score top-20 fused candidates using a cross-encoder (`BAAI/bge-reranker-base` / `ms-marco-MiniLM-L-6-v2`) and retain Top-5 chunks above a minimum relevance threshold (`score >= 0.25`).

### 2.4 Agentic RAG Orchestration (LangGraph)
```mermaid
flowchart LR
    Q["User Turn + History"] --> SG["1. Scope & Safety Guard"]
    SG -->|Out of Scope| REF["Exact Policy Refusal"]
    SG -->|In Scope| PLAN["2. Intent Router\n(Assistant / Roadmap / Interview)"]
    PLAN --> RET["3. Multi-Source Hybrid Retriever\n(Qdrant + Live Market + Resume/JD SQL)"]
    RET --> GRADE["4. Context Relevance Grader"]
    GRADE -->|Insufficient & retries < 1| REWRITE["Query Rewriter"] --> RET
    GRADE -->|Sufficient| GEN["5. Grounded Generator\nInline Citations [C1], [C2]"]
    GEN --> VERIFY["6. Citation & Provenance Verifier"]
    VERIFY --> RESP["Persist Memory & Return Response + Citations"]
```

### 2.5 Grounding, Citations & Memory
- **Citations:** Every retrieved chunk is labeled `[C1]`, `[C2]`, ... in the prompt; output schema separates `answer` (with inline `[C#]` tags) and `citations[]` (`chunk_id`, `title`, `section`, `excerpt`, `score`, `url`).
- **Hallucination Prevention:**
  - Assistant/Roadmap: Verifier node confirms every cited `[C#]` exists in retrieved context and forbids fabricating candidate experience not present in `resume_chunks`. If retrieval returns below threshold, respond transparently about missing evidence.
  - CV Builder: Retain deterministic `filter_skills()` and `enforce_provenance()` from `cv_tailor.py`.
- **Memory:** PostgreSQL `chat_sessions` + `chat_messages` + LangGraph Postgres/Redis checkpointer with sliding-window summarization for long threads.

### 2.6 RAG Evaluation Plan
- Automated offline evaluation pipeline using **RAGAS** (or equivalent LLM-as-judge + deterministic retrieval metrics) against a curated 50+ query golden dataset covering:
  - Retrieval: **Context Precision@5**, **Context Recall@5**, **MRR**.
  - Generation: **Faithfulness**, **Answer Relevancy**, **Citation Grounding Rate**, **Out-of-Scope Refusal Precision**, and **Cross-Tenant Leakage = 0%**.
