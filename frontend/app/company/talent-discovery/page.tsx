"use client";

import RequireAuth from "@/components/RequireAuth";
import { Badge, ButtonLink, Card } from "@/components/ui";

function CompanyTalentDiscoveryContent() {
  return (
    <div className="space-y-6">
      <Card className="space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h1 className="text-xl font-semibold text-slate-900 dark:text-slate-100">
            Talent Discovery
          </h1>
          <Badge tone="warning">Upcoming · Phase 5</Badge>
        </div>
        <p className="text-sm text-slate-600 dark:text-slate-300">
          Consent-gated candidate discovery and explainable hybrid skill matching
          are scheduled for Phase 5.
        </p>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          To protect student privacy, student resumes and personal profiles are never
          exposed to companies until explicit student opt-in consent and server-side
          authorization policies are enabled.
        </p>
      </Card>

      <div className="grid gap-3 sm:grid-cols-2">
        <ButtonLink
          href="/company/job-management"
          variant="primary"
          className="w-full"
        >
          Manage Job Postings →
        </ButtonLink>
        <ButtonLink
          href="/company/company-profile"
          variant="outline"
          className="w-full"
        >
          Company Profile →
        </ButtonLink>
      </div>
    </div>
  );
}

export default function CompanyTalentDiscoveryPage() {
  return (
    <RequireAuth allowedRoles={["company", "admin"]}>
      <CompanyTalentDiscoveryContent />
    </RequireAuth>
  );
}
