"use client";

import RequireAuth from "@/components/RequireAuth";
import { Badge, ButtonLink, Card } from "@/components/ui";

function LearningRoadmapContent() {
  return (
    <div className="space-y-6">
      <Card className="space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h1 className="text-xl font-semibold text-slate-900 dark:text-slate-100">
            Personalized Learning Roadmap
          </h1>
          <Badge tone="warning">Upcoming · Phase 4</Badge>
        </div>
        <p className="text-sm text-slate-600 dark:text-slate-300">
          Persisted week-by-week learning roadmaps with curated Qdrant RAG
          resources and milestone completion tracking are scheduled for Phase 4.
        </p>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Meanwhile, you can run a live Market Scan to rank which missing skills
          unlock the most real job postings per week of learning.
        </p>
      </Card>

      <div className="grid gap-3 sm:grid-cols-3">
        <ButtonLink href="/market" variant="primary" className="w-full">
          Run Live Market Scan →
        </ButtonLink>
        <ButtonLink
          href="/student/skill-gap-analysis"
          variant="outline"
          className="w-full"
        >
          View Skill Gap →
        </ButtonLink>
        <ButtonLink href="/resumes" variant="outline" className="w-full">
          Manage Resumes →
        </ButtonLink>
      </div>
    </div>
  );
}

export default function LearningRoadmapPage() {
  return (
    <RequireAuth allowedRoles={["student", "admin"]}>
      <LearningRoadmapContent />
    </RequireAuth>
  );
}
