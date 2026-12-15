"use client";

import { useEffect, useState } from "react";
import RequireAuth from "@/components/RequireAuth";
import { useAuth } from "@/lib/auth-context";
import {
  Alert,
  Badge,
  Button,
  ButtonLink,
  Card,
  EmptyState,
  Spinner,
} from "@/components/ui";
import * as api from "@/lib/api";
import { ApiError, type StudentSkillGap } from "@/lib/api";

function SkillGapAnalysisContent() {
  const { user } = useAuth();
  const [analysis, setAnalysis] = useState<StudentSkillGap | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function loadAnalysis() {
    setLoading(true);
    setError(null);
    try {
      const data = await api.analyzeSkillGap();
      setAnalysis(data);
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to compute skill gap analysis."
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (!user || (user.role !== "student" && user.role !== "admin")) return;
    void loadAnalysis();
  }, [user]);

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold text-slate-900 dark:text-slate-100">
            Skill Gap Analysis
          </h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Compares your extracted resume skills against open job descriptions on SkillBridge AI.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button
            variant="secondary"
            size="sm"
            loading={loading}
            onClick={() => void loadAnalysis()}
          >
            Refresh analysis
          </Button>
          <ButtonLink href="/student/dashboard" variant="ghost" size="sm">
            Student portal →
          </ButtonLink>
        </div>
      </div>

      {error && <Alert tone="danger">{error}</Alert>}

      {loading ? (
        <div className="flex justify-center py-12">
          <Spinner />
        </div>
      ) : !analysis ? (
        <EmptyState
          title="Analysis unavailable"
          description="Upload a resume and ensure job postings are available to compute your skill gap."
          action={
            <ButtonLink href="/resumes" size="sm">
              Upload resume
            </ButtonLink>
          }
        />
      ) : (
        <div className="space-y-6">
          <div className="grid gap-4 sm:grid-cols-4">
            <Card>
              <p className="text-xs font-medium text-slate-500 dark:text-slate-400">
                Overall Readiness
              </p>
              <p className="mt-2 text-3xl font-semibold text-slate-900 dark:text-slate-100">
                {Math.round(analysis.match_score)}%
              </p>
            </Card>
            <Card>
              <p className="text-xs font-medium text-slate-500 dark:text-slate-400">
                Matched Skills
              </p>
              <p className="mt-2 text-3xl font-semibold text-emerald-600 dark:text-emerald-400">
                {analysis.matched.length}
              </p>
            </Card>
            <Card>
              <p className="text-xs font-medium text-slate-500 dark:text-slate-400">
                Skill Gaps
              </p>
              <p className="mt-2 text-3xl font-semibold text-amber-600 dark:text-amber-400">
                {analysis.gap_count}
              </p>
            </Card>
            <Card>
              <p className="text-xs font-medium text-slate-500 dark:text-slate-400">
                Jobs Analyzed
              </p>
              <p className="mt-2 text-3xl font-semibold text-slate-900 dark:text-slate-100">
                {analysis.jobs_analyzed}
              </p>
            </Card>
          </div>

          <div className="grid gap-6 lg:grid-cols-2">
            <Card>
              <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
                Verified Strengths ({analysis.matched.length})
              </h2>
              <div className="mt-4 flex flex-wrap gap-2">
                {analysis.matched.length === 0 ? (
                  <p className="text-sm text-slate-500 dark:text-slate-400">
                    No overlapping skills detected yet. Upload a PDF resume first.
                  </p>
                ) : (
                  analysis.matched.map((skill) => (
                    <Badge key={skill} tone="success">
                      {skill}
                    </Badge>
                  ))
                )}
              </div>
            </Card>

            <Card>
              <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
                Top Missing Skills ({analysis.missing.length})
              </h2>
              <div className="mt-4 flex flex-wrap gap-2">
                {analysis.missing.length === 0 ? (
                  <p className="text-sm text-slate-500 dark:text-slate-400">
                    No skill gaps found across active job descriptions.
                  </p>
                ) : (
                  analysis.missing.map((skill) => (
                    <Badge key={skill} tone="warning">
                      {skill}
                    </Badge>
                  ))
                )}
              </div>
            </Card>
          </div>

          <Card>
            <div className="flex flex-wrap items-center justify-between gap-3">
              <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
                Actionable Recommendations
              </h2>
              <div className="flex flex-wrap gap-2">
                <ButtonLink href="/market" variant="outline" size="sm">
                  Open Market Scan →
                </ButtonLink>
                <ButtonLink href="/student/learning-roadmap" variant="secondary" size="sm">
                  Learning Roadmap →
                </ButtonLink>
              </div>
            </div>
            {analysis.recommendations.length === 0 ? (
              <p className="mt-3 text-sm text-slate-500 dark:text-slate-400">
                Upload a resume or browse live job postings for personalized next steps.
              </p>
            ) : (
              <ul className="mt-4 list-disc space-y-2 pl-5 text-sm text-slate-700 dark:text-slate-300">
                {analysis.recommendations.map((rec, idx) => (
                  <li key={idx}>{rec}</li>
                ))}
              </ul>
            )}
          </Card>
        </div>
      )}
    </div>
  );
}

export default function SkillGapAnalysisPage() {
  return (
    <RequireAuth allowedRoles={["student", "admin"]}>
      <SkillGapAnalysisContent />
    </RequireAuth>
  );
}
