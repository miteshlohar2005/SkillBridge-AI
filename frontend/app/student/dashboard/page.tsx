"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import RequireAuth from "@/components/RequireAuth";
import { useAuth } from "@/lib/auth-context";
import {
  Alert,
  Badge,
  Button,
  ButtonLink,
  Card,
  Spinner,
} from "@/components/ui";
import * as api from "@/lib/api";
import { ApiError, type StudentSkillGap } from "@/lib/api";

function StudentDashboardContent() {
  const { user } = useAuth();
  const [resumeCount, setResumeCount] = useState<number | null>(null);
  const [jobCount, setJobCount] = useState<number | null>(null);
  const [skills, setSkills] = useState<string[]>([]);
  const [skillGap, setSkillGap] = useState<StudentSkillGap | null>(null);
  const [loadingGap, setLoadingGap] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!user || (user.role !== "student" && user.role !== "admin")) return;

    let cancelled = false;
    setError(null);

    Promise.all([api.getResumes(), api.getJobs(), api.getStudentSkills()])
      .then(([resumes, jobs, skillData]) => {
        if (cancelled) return;
        setResumeCount(resumes.length);
        setJobCount(jobs.length);
        setSkills(skillData.skills);
      })
      .catch((err) => {
        if (!cancelled) {
          setError(
            err instanceof ApiError
              ? err.message
              : "Failed to load student dashboard data."
          );
        }
      });

    return () => {
      cancelled = true;
    };
  }, [user]);

  async function handleAnalyzeSkillGap() {
    setLoadingGap(true);
    setError(null);
    try {
      const result = await api.analyzeSkillGap();
      setSkillGap(result);
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Skill gap analysis failed."
      );
    } finally {
      setLoadingGap(false);
    }
  }

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold text-slate-900 dark:text-slate-100">
            Welcome back{user ? `, ${user.full_name}` : ""}
          </h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Student intelligence overview, resume skills, and career tools.
          </p>
        </div>
        {user && <Badge>{user.role}</Badge>}
      </div>

      {error && <Alert tone="danger">{error}</Alert>}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <Card>
          <p className="text-sm text-slate-500">Resumes uploaded</p>
          <p className="mt-2 text-3xl font-semibold text-slate-900 dark:text-slate-100">
            {resumeCount ?? "…"}
          </p>
          <Link href="/student/resume-intelligence">
            <Button variant="ghost" className="mt-4 px-0">
              Manage resumes →
            </Button>
          </Link>
        </Card>

        <Card>
          <p className="text-sm text-slate-500">Jobs available</p>
          <p className="mt-2 text-3xl font-semibold text-slate-900 dark:text-slate-100">
            {jobCount ?? "…"}
          </p>
          <Link href="/student/job-opportunities">
            <Button variant="ghost" className="mt-4 px-0">
              View job matches →
            </Button>
          </Link>
        </Card>

        <Card>
          <p className="text-sm text-slate-500">Extracted Skills ({skills.length})</p>
          <p className="mt-2 text-sm text-slate-700 dark:text-slate-300">
            {skills.length > 0
              ? `${skills.slice(0, 5).join(", ")}${skills.length > 5 ? "…" : ""}`
              : "Upload a resume to extract skills"}
          </p>
          <Button
            variant="primary"
            onClick={handleAnalyzeSkillGap}
            loading={loadingGap}
            disabled={skills.length === 0}
            className="mt-4 w-full"
          >
            {loadingGap ? "Analyzing..." : "Analyze Skill Gap →"}
          </Button>
        </Card>
      </div>

      {loadingGap && (
        <div className="flex justify-center py-4">
          <Spinner />
        </div>
      )}

      {skillGap && (
        <Card className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
              Aggregate Skill Gap Summary ({skillGap.jobs_analyzed} open jobs)
            </h2>
            <Badge variant="default">{Math.round(skillGap.match_score)}% coverage</Badge>
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                Matched ({skillGap.matched.length})
              </p>
              <div className="flex flex-wrap gap-2">
                {skillGap.matched.map((s) => (
                  <Badge key={s} tone="success">
                    {s}
                  </Badge>
                ))}
              </div>
            </div>
            <div>
              <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                Missing ({skillGap.gap_count})
              </p>
              <div className="flex flex-wrap gap-2">
                {skillGap.missing.map((s) => (
                  <Badge key={s} tone="danger">
                    {s}
                  </Badge>
                ))}
              </div>
            </div>
          </div>
          <ButtonLink href="/student/skill-gap-analysis" variant="secondary" size="sm">
            Open Full Skill Gap View →
          </ButtonLink>
        </Card>
      )}

      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <ButtonLink href="/student/skills" variant="outline">
          My Skills →
        </ButtonLink>
        <ButtonLink href="/student/ats-cv-builder" variant="outline">
          ATS CV Builder →
        </ButtonLink>
        <ButtonLink href="/student/career-ai-assistant" variant="outline">
          Career AI Assistant →
        </ButtonLink>
        <ButtonLink href="/market" variant="outline">
          Live Market Scan →
        </ButtonLink>
        <ButtonLink href="/student/learning-roadmap" variant="outline">
          Learning Roadmap →
        </ButtonLink>
        <ButtonLink href="/student/interview-preparation" variant="outline">
          Interview Prep →
        </ButtonLink>
        <ButtonLink href="/student/profile" variant="outline">
          Student Profile →
        </ButtonLink>
        <ButtonLink href="/student/settings" variant="outline">
          Account Settings →
        </ButtonLink>
      </div>
    </div>
  );
}

export default function StudentDashboardPage() {
  return (
    <RequireAuth allowedRoles={["student", "admin"]}>
      <StudentDashboardContent />
    </RequireAuth>
  );
}
