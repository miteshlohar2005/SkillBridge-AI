"use client";

import RequireAuth from "@/components/RequireAuth";
import { Badge, ButtonLink, Card } from "@/components/ui";

function InterviewPreparationContent() {
  return (
    <div className="space-y-6">
      <Card className="space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h1 className="text-xl font-semibold text-slate-900 dark:text-slate-100">
            AI Interview Preparation
          </h1>
          <Badge tone="warning">Upcoming · Phase 4</Badge>
        </div>
        <p className="text-sm text-slate-600 dark:text-slate-300">
          Stateful mock interview sessions (technical, behavioral, and system design
          rounds) with rubric-based scoring and grounded citations will be introduced
          in Phase 4 alongside LangGraph agentic orchestration.
        </p>
      </Card>

      <Card className="space-y-2">
        <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
          Planned Phase 4 Capabilities
        </h2>
        <ul className="list-disc space-y-1 pl-5 text-sm text-slate-600 dark:text-slate-300">
          <li>Role- and resume-grounded mock interview rounds</li>
          <li>Structured rubric scoring and adaptive follow-up questions</li>
          <li>Source-cited feedback linked to resume evidence and job requirements</li>
        </ul>
      </Card>

      <div className="grid gap-3 sm:grid-cols-2">
        <ButtonLink href="/jobs" variant="primary" className="w-full">
          Run Job Career Analysis →
        </ButtonLink>
        <ButtonLink href="/student/dashboard" variant="outline" className="w-full">
          Back to Student Dashboard →
        </ButtonLink>
      </div>
    </div>
  );
}

export default function InterviewPreparationPage() {
  return (
    <RequireAuth allowedRoles={["student", "admin"]}>
      <InterviewPreparationContent />
    </RequireAuth>
  );
}
