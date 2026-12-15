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
import { ApiError, type StudentSkillsResponse } from "@/lib/api";

function StudentSkillsContent() {
  const { user } = useAuth();
  const [data, setData] = useState<StudentSkillsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!user || (user.role !== "student" && user.role !== "admin")) return;

    let cancelled = false;
    setLoading(true);
    setError(null);

    api
      .getStudentSkills()
      .then((res) => {
        if (!cancelled) {
          setData(res);
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setError(
            err instanceof ApiError
              ? err.message
              : "Failed to load student skill inventory."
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
            Skills &amp; Competencies
          </h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Taxonomy-normalized skills extracted across your uploaded PDF resumes.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <ButtonLink href="/resumes" variant="secondary" size="sm">
            Upload resume
          </ButtonLink>
          <ButtonLink href="/student/skill-gap-analysis" size="sm">
            Run skill gap analysis
          </ButtonLink>
        </div>
      </div>

      {error && <Alert tone="danger">{error}</Alert>}

      {loading ? (
        <div className="flex justify-center py-12">
          <Spinner />
        </div>
      ) : !data || data.skills.length === 0 ? (
        <EmptyState
          title="No verified skills found"
          description="Upload a PDF resume on the Resumes page so SkillBridge AI can extract and categorize your skills."
          action={
            <ButtonLink href="/resumes" size="sm">
              Upload PDF resume
            </ButtonLink>
          }
        />
      ) : (
        <div className="space-y-6">
          <Card>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
                All Extracted Skills ({data.skills.length})
              </h2>
              <Badge tone="neutral">
                Across {data.resume_count} resume{data.resume_count === 1 ? "" : "s"}
              </Badge>
            </div>
            <div className="mt-4 flex flex-wrap gap-2">
              {data.skills.map((skill) => (
                <Badge key={skill} variant="default">
                  {skill}
                  {data.proficiency[skill] ? ` (${data.proficiency[skill]})` : ""}
                </Badge>
              ))}
            </div>
          </Card>

          <div className="grid gap-4 md:grid-cols-2">
            {Object.entries(data.categories).map(([category, items]) => (
              <Card key={category}>
                <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-700 dark:text-slate-300">
                  {category} ({items.length})
                </h3>
                <div className="mt-3 flex flex-wrap gap-2">
                  {items.map((skill) => (
                    <Badge key={skill} variant="neutral">
                      {skill}
                    </Badge>
                  ))}
                </div>
              </Card>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default function StudentSkillsPage() {
  return (
    <RequireAuth allowedRoles={["student", "admin"]}>
      <StudentSkillsContent />
    </RequireAuth>
  );
}
