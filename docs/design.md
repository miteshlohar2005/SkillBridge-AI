# SkillBridge AI — UI/UX Design System

---

## 1. Design Philosophy

SkillBridge AI serves four distinct institutional and career audiences (Students, Companies, Colleges, Admins). The UI must evolve from a flat single-page-container hackathon UI into a **high-trust, information-dense, accessible B2B/B2C SaaS platform** with clear visual hierarchy, responsive navigation across desktop and mobile, and explainable AI provenance.

---

## 2. Brand & Color System [PROPOSED]

Preserve the existing Indigo `brand` family while adding semantic role accents and neutral surfaces:

| Token | Value / Tailwind Class | Usage |
| :--- | :--- | :--- |
| **Primary Brand** | `#4f46e5` (`indigo-600`), hover `#4338ca` (`indigo-700`), tint `#eef2ff` (`indigo-50`) | Primary CTAs, active nav states, progress bars |
| **Canvas Background** | `#f8fafc` (`slate-50`) | App shell background |
| **Surface / Card** | `#ffffff` with `border-slate-200` | Cards, panels, tables, drawers |
| **Text Primary / Muted** | `#0f172a` (`slate-900`) / `#64748b` (`slate-500`) | Headings, body, captions |
| **Success (Matched / Verified)** | `#059669` (`emerald-600`) / `#d1fae5` (`emerald-100`) | Matched skills, rising trends, verified provenance |
| **Warning (Partial / Review)** | `#d97706` (`amber-600`) / `#fef3c7` (`amber-100`) | AI warnings, new ATS keywords, pending states |
| **Danger (Gap / Error)** | `#dc2626` (`red-600`) / `#fee2e2` (`red-100`) | Missing skills, falling trends, validation errors |
| **Info / Citation Chip** | `#0284c7` (`sky-600`) / `#e0f2fe` (`sky-100`) | RAG source citations and external evidence links |

---

## 3. Typography & Spacing

- **Font Stack:** `Inter` (UI/prose) + `JetBrains Mono` (code, API keys, skill tags, ATS scores, latency `ms` trace).
- **Scale:**
  - Page Title: `text-2xl font-semibold tracking-tight text-slate-900`
  - Section Heading: `text-base font-semibold text-slate-900`
  - Stat Metric: `text-3xl font-bold tabular-nums`
  - Body / Table: `text-sm leading-relaxed`
  - Metadata / Labels: `text-xs font-medium uppercase tracking-wide text-slate-500`
- **Grid & Container:**
  - Authenticated App Shell: Fixed collapsible left sidebar (`240px` desktop, slide-over drawer on `< 768px` mobile) + top utility bar (`56px` height with breadcrumb, tenant/role badge, user menu).
  - Max content width: `max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6`.

---

## 4. Core Component Library Extensions

Extend `frontend/components/ui.tsx` cleanly without heavy UI-kit bloat:
1. **Navigation Shell (`AppShell.tsx`):** Role-aware sidebar + responsive mobile hamburger drawer (resolves current missing mobile navigation in `Navbar.tsx`).
2. **Data Display:** `DataTable` (sortable, paginated, empty/loading states), `StatCard` (delta + hint), `ProgressBar` / `SkillRadarChart` (Recharts or lightweight SVG), `Timeline` (for Learning Roadmaps and Agent Traces).
3. **AI & RAG UX Patterns:**
   - **Citation Chips (`CitationPill.tsx`):** Inline `[1]`, `[2]` clickable pills in Assistant & Interview responses opening a side/expandable source drawer showing exact chunk text, document title, and similarity/rerank score.
   - **Provenance Diff Banner (`ProvenanceNotice.tsx`):** Preserves CV Builder's transparent display of removed/flagged claims.
   - **Streaming / Step Trace Indicator:** Real-time LangGraph step status (`Retrieving resume...` -> `Checking market gaps...` -> `Verifying citations...`).
4. **Feedback & Forms:** `Modal` / `Drawer`, `Tabs`, `Toast` notifications, `FileDropzone` (PDF/DOCX with size & format hints), `ConfirmDialog` (for destructive actions like account deactivation or resume deletion).

---

## 5. Portal-Specific Information Architecture

- **Student Portal (`/student/...` or `/dashboard`):**
  - Overview: Placement readiness score, top 3 skill-gap ROI recommendations, active roadmap progress, recent applications.
  - Resumes, Market Scan, CV Builder, Learning Roadmap, Mock Interviews, Project Marketplace, Career Assistant.
- **Company Portal (`/company/...`):**
  - Active Jobs & Projects, Candidate Match Leaderboard (with explainable matched/missing skill chips + project verification), Pipeline Board.
- **College & Placement Portal (`/college/...`):**
  - Cohort Readiness KPIs, Batch Skill-Gap Matrix (skills vs. % of cohort proficient), Placement Drives, Institutional Knowledge Upload.
- **Admin Dashboard (`/admin/...`):**
  - Tenant & Role Directory, Qdrant Collection & Ingestion Monitor, RAG Evaluation Scorecards (Faithfulness, Context Recall), Audit Log Explorer.
