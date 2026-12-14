# SkillBridge AI — Database Design (Existing & Proposed)

---

## 1. Current Database Schema (Phase 1 Baseline) [VERIFIED]

Managed by Alembic (`alembic==1.20.1`, `render_as_batch=True`, head revision `a1b2c3d4e5f6`):

| Table | Columns (Actual Types) | Phase 1 Status |
| :--- | :--- | :--- |
| `users` | `id` (PK), `full_name` (`String(100)`), `email` (`String(255)`, unique), `password` (`String(255)`), `role` (`String(20)`, default `'student'`), `approval_status` (`String(20)`, default `'approved'`), `is_active` (`Boolean`), `created_at` (`DateTime(timezone=True)`), `updated_at` (`DateTime(timezone=True)`) | Hardened with RBAC & approval workflow; organization FK deferred to Phase 2. |
| `resumes` | `id` (PK), `user_id` (FK `users.id`, indexed), `original_filename` (`String(255)`), `stored_filename` (`String(255)`), `file_path` (`String(500)`), `file_type` (`String(50)`), `status` (`String(20)`), `created_at` (`DateTime(timezone=True)`), `extracted_text` (`Text`) | Widened columns, fixed timestamp & `'processed'` status; `parsed_sections` JSONB deferred to Phase 2/3. |
| `jobs` | `id` (PK), `title` (`String(255)`), `description` (`Text`), `company` (`String(255)`), `location` (`String(255)` nullable), `experience_required` (`String(255)` nullable), `required_skills` (`Text` nullable), `created_by` (FK `users.id` `SET NULL`, indexed), `created_at` (`DateTime(timezone=True)`) | Widened `required_skills` to `Text`, added creator ownership; `organization_id` deferred to Phase 2. |

---

## 2. Proposed Multi-Tenant Relational Schema [PROPOSED]

All tables use `DateTime(timezone=True)` timestamps, explicit foreign key indexes, and Alembic-managed migrations.

```mermaid
erDiagram
    organizations ||--o{ users : "belongs_to"
    organizations ||--o{ jobs : "publishes"
    organizations ||--o{ industry_projects : "sponsors"
    users ||--o{ resumes : "owns"
    users ||--o{ learning_roadmaps : "follows"
    users ||--o{ chat_sessions : "converses"
    users ||--o{ interview_sessions : "practices"
    users ||--o{ job_applications : "submits"
    users ||--o{ project_applications : "applies"
    resumes ||--o{ resume_skills : "has"
    skills ||--o{ resume_skills : "referenced_in"
    jobs ||--o{ job_applications : "receives"
    industry_projects ||--o{ project_applications : "receives"
    chat_sessions ||--o{ chat_messages : "contains"
    organizations ||--o{ audit_logs : "scoped_to"
```

### Key New & Updated Tables
1. **`organizations`**: `id`, `name`, `type` (`company` | `college`), `domain`, `is_verified`, `created_at`.
2. **`users` (extended)**: add `role` (`student` | `company` | `college` | `admin`), `organization_id` (nullable FK `organizations.id`), `cohort_id` (nullable FK), `created_at`, `updated_at`.
3. **`refresh_tokens`**: `id`, `user_id` (FK), `token_hash` (unique), `expires_at`, `revoked_at`, `created_at`.
4. **`resumes` (extended)**: widen `original_filename`/`stored_filename`/`file_path` (`255`/`500`), change `created_at` to `DateTime(timezone=True)`, add `parsed_sections` (`JSONB`), `vector_indexed_at`, `chunk_count`.
5. **`skills` & `resume_skills`**: normalized canonical skill catalog (`id`, `name`, `category`, `aliases` JSONB, `estimated_weeks`) and M:N join (`resume_id`, `skill_id`, `proficiency_evidence`, `verified_by`).
6. **`jobs` (extended)**: add `organization_id` (FK), `created_by` (FK `users.id`), `required_skills_json` (`JSONB`), `status` (`open` | `closed`), `visibility` (`public` | `college_exclusive`), `created_at`.
7. **`job_applications`**: `id`, `job_id`, `student_id`, `resume_id`, `match_score`, `status` (`applied` | `shortlisted` | `rejected` | `hired`), `created_at`.
8. **`industry_projects` & `project_applications`**: `id`, `organization_id`, `title`, `description`, `required_skills` (`JSONB`), `duration_weeks`, `status`; applications + submission URLs + company verification badge.
9. **`learning_roadmaps` & `roadmap_milestones`**: persisted skill-gap learning plans with `target_role`, `skill`, `week_number`, `resources_json` (with citations), `completed_at`.
10. **`chat_sessions` & `chat_messages`**: `session_id` (UUID), `user_id`, `job_id`, `resume_id`, `mode` (`career` | `roadmap` | `general`), message `role`, `content`, `citations_json`, `trace_json`, `created_at`.
11. **`interview_sessions` & `interview_turns`**: `id`, `user_id`, `job_id`, `resume_id`, `round_type`, `status`, turns with question, candidate answer, rubric score, grounded feedback, and citations.
12. **`college_cohorts`**: `id`, `organization_id`, `name`, `graduation_year`, `department`.
13. **`rag_documents` & `rag_eval_runs`**: track ingested knowledge documents (`doc_id`, `tenant_id`, `visibility`, `checksum`, `qdrant_point_ids`) and evaluation metrics (`context_precision`, `context_recall`, `faithfulness`, `answer_relevancy`, `run_at`).
14. **`audit_logs`**: `id`, `actor_user_id`, `organization_id`, `action`, `resource_type`, `resource_id`, `metadata_json`, `ip_address`, `created_at`.
