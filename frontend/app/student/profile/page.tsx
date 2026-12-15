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
import { ApiError, type StudentProfileSummary } from "@/lib/api";

function StudentProfileContent() {
  const { user } = useAuth();
  const [profile, setProfile] = useState<StudentProfileSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!user || (user.role !== "student" && user.role !== "admin")) return;

    let cancelled = false;
    setLoading(true);
    setError(null);

    api
      .getStudentProfile()
      .then((data) => {
        if (!cancelled) {
          setProfile(data);
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setError(
            err instanceof ApiError
              ? err.message
              : "Failed to load student profile."
          );
        }
      })
      .finally(() => {
        if (!cancelled) {
          setLoading(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, [user]);

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold text-slate-900 dark:text-slate-100">
            Student Profile
          </h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Verified account identity, institutional affiliation, and extracted resume skills.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <ButtonLink href="/student/settings" variant="secondary" size="sm">
            Account settings
          </ButtonLink>
          <ButtonLink href="/resumes" size="sm">
            Manage resumes
          </ButtonLink>
        </div>
      </div>

      {error && <Alert tone="danger">{error}</Alert>}

      {loading ? (
        <div className="flex justify-center py-12">
          <Spinner />
        </div>
      ) : !profile ? (
        <EmptyState
          title="Profile unavailable"
          description="Sign in with a student account to view your profile details."
        />
      ) : (
        <div className="space-y-6">
          <Card>
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <h2 className="text-lg font-semibold text-slate-900 dark:text-slate-100">
                  {profile.full_name}
                </h2>
                <p className="text-sm text-slate-500 dark:text-slate-400">
                  {profile.email}
                </p>
              </div>
              <div className="flex flex-wrap gap-2">
                <Badge tone="neutral">{profile.role}</Badge>
                <Badge
                  tone={
                    profile.approval_status === "approved"
                      ? "success"
                      : profile.approval_status === "rejected"
                        ? "danger"
                        : "warning"
                  }
                >
                  {profile.approval_status}
                </Badge>
              </div>
            </div>

            <div className="mt-6 grid gap-4 border-t border-slate-200 pt-6 sm:grid-cols-3 dark:border-slate-800">
              <div>
                <p className="text-xs font-medium uppercase tracking-wider text-slate-500 dark:text-slate-400">
                  College / Organization
                </p>
                <p className="mt-1 text-sm font-medium text-slate-900 dark:text-slate-100">
                  {profile.organization_name ?? "Independent Student"}
                </p>
              </div>
              <div>
                <p className="text-xs font-medium uppercase tracking-wider text-slate-500 dark:text-slate-400">
                  Assigned Cohort
                </p>
                <p className="mt-1 text-sm font-medium text-slate-900 dark:text-slate-100">
                  {profile.cohort_name ?? "Not assigned"}
                </p>
              </div>
              <div>
                <p className="text-xs font-medium uppercase tracking-wider text-slate-500 dark:text-slate-400">
                  Resumes Uploaded
                </p>
                <p className="mt-1 text-sm font-medium text-slate-900 dark:text-slate-100">
                  {profile.resume_count}
                </p>
              </div>
            </div>
          </Card>

          <Card>
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
                  Extracted Resume Skills
                </h2>
                <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
                  {profile.last_resume_processed
                    ? `Last parsed on ${new Date(profile.last_resume_processed).toLocaleDateString()}`
                    : "Upload and process a PDF resume to populate your verified skill inventory."}
                </p>
              </div>
              <ButtonLink href="/student/skills" variant="outline" size="sm">
                View skill breakdown →
              </ButtonLink>
            </div>

            {profile.skills.length === 0 ? (
              <div className="mt-4">
                <EmptyState
                  title="No skills extracted yet"
                  description="Upload a PDF resume to extract your skills automatically."
                  action={
                    <ButtonLink href="/resumes" size="sm">
                      Upload resume
                    </ButtonLink>
                  }
                />
              </div>
            ) : (
              <div className="mt-4 flex flex-wrap gap-2">
                {profile.skills.map((skill) => (
                  <Badge key={skill} variant="default">
                    {skill}
                  </Badge>
                ))}
              </div>
            )}
          </Card>
        </div>
      )}
    </div>
  );
}

export default function StudentProfilePage() {
  return (
    <RequireAuth allowedRoles={["student", "admin"]}>
      <StudentProfileContent />
    </RequireAuth>
  );
}
