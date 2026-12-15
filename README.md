# SkillBridge AI (formerly SkillRadar / AI Career Intelligence Platform)

An Industry-Academia Intelligence Platform built with FastAPI, Next.js 14, PostgreSQL/SQLite, Alembic, ChromaDB (migrating to Qdrant in Phase 3), Groq, and SerpApi.

## Features (Phase 1 & Phase 2.1 Multi-Tenant Portals)

- **Auth & RBAC** — JWT authentication (`python-jose` + SHA-256 pre-hashed `bcrypt`), sliding-window auth rate limiting, role-based access (`student`, `company`, `college`, `admin`), admin approval for company/college accounts, and CLI admin provisioning (`python -m app.cli create-admin`).
- **Multi-Tenant Role Portals** — Role-scoped frontend portals (`/student/*`, `/company/*`, `/college/*`, `/admin/*`) backed by tenant-isolated backend routers (`/organizations/*`, `/admin/*`, `/college/*`, `/company/*`, `/students/me/*`), with clear upcoming-phase indicators for Phase 4 (LangGraph memory/citations, Learning Roadmaps, Interview Prep) and Phase 5 (Consent-gated Talent Discovery).
- **Secure Resume Upload & Parsing** — Validated PDF upload (extension, `%PDF-` signature, 5 MB default cap, UUID filenames), PyMuPDF extraction, and unified skill taxonomy extraction.
- **Job Management & Matching** — Company/admin-protected job CRUD (with org ownership, status, and visibility), skill-overlap matching, career analysis, and profile management.
- **AI Career Advice & Assistant** — Groq-backed career advice and ChromaDB-grounded career assistant (strictly fails with HTTP `503` when `GROQ_API_KEY` is unconfigured; zero fabricated AI responses).
- **Live Market Intelligence (SerpApi)** — Ranks missing skills by jobs unlocked per week using live Google Jobs and 12-month Google Trends data with 24h file caching.
- **ATS CV Builder** — Rewrites resumes for target jobs using Groq with deterministic anti-fabrication provenance checks (`cv_tailor.py`) and exports ATS-clean PDF and DOCX files.

## Tech stack

| Layer    | Tech |
|----------|------|
| Frontend | Next.js 14 (App Router), React 18, TypeScript, Tailwind CSS |
| Backend  | FastAPI, SQLAlchemy 2.0, Alembic, Pydantic v2 |
| Auth     | JWT (`python-jose`), `passlib`/`bcrypt`, RBAC (`student`/`company`/`college`/`admin`) |
| AI/RAG   | Groq (LLM inference), ChromaDB (Phase 1 local vector store; Qdrant planned in Phase 3) |
| Database | SQLite by default (`alembic upgrade head`), PostgreSQL 16 in Docker |

## Running locally

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate             # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env              # REQUIRED: set a strong JWT_SECRET (>= 32 chars)
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

Provision an administrator account (interactive password prompt):

```bash
cd backend
python -m app.cli create-admin --full-name "Platform Admin" --email admin@example.com
```

The API is served at `http://localhost:8000`; interactive docs at `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm ci
cp .env.local.example .env.local
npm run dev
```

Open `http://localhost:3000`.

## Environment variables

**`backend/.env`** (see `backend/.env.example`)

| Variable | Purpose |
|----------|---------|
| `DATABASE_URL` | SQLAlchemy connection string (defaults to `sqlite:///./app.db`) |
| `JWT_SECRET` | **Required** (>= 32 random chars; startup fails if missing or weak) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT access token lifetime in minutes (default `60`) |
| `GROQ_API_KEY` | Enables `/ai-advice`, `/assistant`, and `/cv/tailor` endpoints |
| `GROQ_MODEL` | Groq model identifier (default `openai/gpt-oss-20b`) |
| `SERPAPI_KEY` | Enables `/market/scan` and `/cv/job-search` endpoints |

**`frontend/.env.local`** (see `frontend/.env.local.example`)

| Variable | Purpose |
|----------|---------|
| `NEXT_PUBLIC_API_URL` | Base URL of the backend API |

## Running with Docker

```bash
cp .env.example .env     # fill in POSTGRES_PASSWORD, JWT_SECRET (>= 32 chars), GROQ_API_KEY, SERPAPI_KEY
docker compose up --build
```

Services:
- `frontend`: `http://localhost:3000`
- `backend`: `http://localhost:8000` (runs `alembic upgrade head` on startup; healthcheck at `/api/v1/health`)
- `db`: PostgreSQL 16 (`postgres_data` volume)

## Tests

```bash
cd backend
pytest -v
```

```bash
cd frontend
npm run lint
npx tsc --noEmit
npm run build
```

## Documentation

- `docs/` — Phase 0 audit report, PRD, target architecture, RBAC/security specs, database design, RAG architecture, API reference, roadmap (`phases.md`), and `phase-1-report.md`.
- `Project Documentation/` — Original v1.0 design PDFs prepared by Akshay Mohan (preserved attribution).
- `HACKATHON.md` — Original SkillRadar SerpApi India Hackathon 2026 submission notes.
