"use client";

import { useEffect, useState } from "react";
import RequireAuth from "@/components/RequireAuth";
import { useAuth } from "@/lib/auth-context";
import {
  Alert,
  Badge,
  ButtonLink,
  Card,
  EmptyState,
  Spinner,
} from "@/components/ui";
import * as api from "@/lib/api";
import { ApiError, type Job, type Organization } from "@/lib/api";

function CompanyDashboardContent() {
  const { user } = useAuth();
  const [jobs, setJobs] = useState<Job[]>([]);
  const [organizations, setOrganizations] = useState<Organization[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!user || (user.role !== "company" && user.role !== "admin")) {
      setLoading(false);
      return;
    }

    let cancelled = false;
    setLoading(true);
    setError(null);

    Promise.all([api.getCompanyJobs(), api.getUserOrganizations()])
      .then(([j, orgs]) => {
        if (cancelled) return;
        setJobs(j);
        setOrganizations(orgs);
      })
      .catch((err) => {
        if (!cancelled) {
          setError(
            err instanceof ApiError
              ? err.message
              : "Failed to load company dashboard."
          );
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [user]);

  return (
    <div className="space-y-6">
      <Card>
        <h1 className="text-xl font-semibold text-slate-900 dark:text-slate-100">
          Company Dashboard
        </h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          Welcome{user ? `, ${user.full_name}` : ""}. Manage your organization&apos;s
          job postings and hiring visibility.
        </p>
      </Card>

      {error && <Alert tone="danger">{error}</Alert>}

      {loading ? (
        <div className="flex justify-center py-12">
          <Spinner />
        </div>
      ) : (
        <>
          <Card className="space-y-4">
            <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
              Your Job Postings ({jobs.length})
            </h2>
            {jobs.length === 0 ? (
              <EmptyState
                title="No job postings yet"
                description="Create your first job posting in Job Management."
              />
            ) : (
              <div className="space-y-3">
                {jobs.map((job) => (
                  <div
                    key={job.id}
                    className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-200 p-4 dark:border-slate-800"
                  >
                    <div>
                      <p className="font-medium text-slate-900 dark:text-slate-100">
                        {job.title}
                      </p>
                      <p className="text-sm text-slate-500">
                        {job.company}
                        {job.location ? ` · ${job.location}` : ""}
                      </p>
                    </div>
                    <div className="flex items-center gap-3">
                      <Badge tone={job.status === "open" ? "success" : "neutral"}>
                        {job.status || "open"}
                      </Badge>
                      <ButtonLink
                        href={`/jobs/${job.id}`}
                        variant="ghost"
                        size="sm"
                      >
                        View →
                      </ButtonLink>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </Card>

          <Card className="space-y-3">
            <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
              Your Organizations ({organizations.length})
            </h2>
            {organizations.length === 0 ? (
              <p className="text-sm text-slate-500">
                No linked organizations yet.
              </p>
            ) : (
              organizations.map((org) => (
                <div
                  key={org.id}
                  className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3 last:border-b-0 dark:border-slate-800"
                >
                  <div>
                    <p className="font-medium text-slate-900 dark:text-slate-100">
                      {org.name}
                    </p>
                    <p className="text-xs text-slate-500">
                      {org.member_count} members · {org.type}
                    </p>
                  </div>
                  <Badge tone={org.is_verified ? "success" : "warning"}>
                    {org.is_verified ? "Verified" : "Pending"}
                  </Badge>
                </div>
              ))
            )}
          </Card>
        </>
      )}

      <div className="grid gap-3 sm:grid-cols-3">
        <ButtonLink
          href="/company/job-management"
          variant="primary"
          className="w-full"
        >
          Manage Jobs →
        </ButtonLink>
        <ButtonLink
          href="/company/talent-discovery"
          variant="outline"
          className="w-full"
        >
          Talent Discovery →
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

export default function CompanyDashboardPage() {
  return (
    <RequireAuth allowedRoles={["company", "admin"]}>
      <CompanyDashboardContent />
    </RequireAuth>
  );
}
