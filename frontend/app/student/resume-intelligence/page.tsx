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
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeaderCell,
  TableRow,
} from "@/components/ui";
import * as api from "@/lib/api";
import { ApiError, type Resume, type ResumeAnalysis } from "@/lib/api";

function ResumeIntelligenceContent() {
  const { user } = useAuth();
  const [resumes, setResumes] = useState<Resume[]>([]);
  const [analyses, setAnalyses] = useState<Record<number, ResumeAnalysis>>({});
  const [loading, setLoading] = useState(true);
  const [analyzingId, setAnalyzingId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!user || (user.role !== "student" && user.role !== "admin")) return;

    let cancelled = false;
    setLoading(true);
    setError(null);

    api
      .getResumes()
      .then((data) => {
        if (!cancelled) {
          setResumes(data);
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setError(
            err instanceof ApiError ? err.message : "Failed to load resumes."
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

  async function handleInspectSkills(resumeId: number) {
    setAnalyzingId(resumeId);
    setError(null);
    try {
      const result = await api.analyzeResume(resumeId);
      setAnalyses((prev) => ({ ...prev, [resumeId]: result }));
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : "Failed to analyze resume skills."
      );
    } finally {
      setAnalyzingId(null);
    }
  }

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold text-slate-900 dark:text-slate-100">
            Resume Intelligence
          </h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Review uploaded PDF resumes, verify parsing status, and inspect extracted skills.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <ButtonLink href="/resumes" size="sm">
            Upload PDF resume
          </ButtonLink>
          <ButtonLink href="/student/ats-cv-builder" variant="secondary" size="sm">
            ATS CV Builder
          </ButtonLink>
        </div>
      </div>

      {error && <Alert tone="danger">{error}</Alert>}

      <Card>
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
            Uploaded Resumes ({resumes.length})
          </h2>
          <ButtonLink href="/student/skills" variant="outline" size="sm">
            View combined skill profile →
          </ButtonLink>
        </div>

        {loading ? (
          <div className="flex justify-center py-10">
            <Spinner />
          </div>
        ) : resumes.length === 0 ? (
          <EmptyState
            title="No resumes uploaded"
            description="Upload a PDF resume to inspect extracted skills and match against open roles."
            action={
              <ButtonLink href="/resumes" size="sm">
                Upload first resume
              </ButtonLink>
            }
          />
        ) : (
          <div className="overflow-x-auto">
            <Table>
              <TableHead>
                <TableRow>
                  <TableHeaderCell>Filename</TableHeaderCell>
                  <TableHeaderCell>Status</TableHeaderCell>
                  <TableHeaderCell>Uploaded</TableHeaderCell>
                  <TableHeaderCell>Extracted Skills</TableHeaderCell>
                  <TableHeaderCell>Action</TableHeaderCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {resumes.map((resume) => {
                  const analysis = analyses[resume.id];
                  const normalizedStatus = resume.status.toLowerCase();
                  return (
                    <TableRow key={resume.id}>
                      <TableCell className="font-medium text-slate-900 dark:text-slate-100">
                        {resume.original_filename}
                      </TableCell>
                      <TableCell>
                        <Badge
                          tone={
                            normalizedStatus === "processed"
                              ? "success"
                              : normalizedStatus === "failed"
                                ? "danger"
                                : "warning"
                          }
                        >
                          {resume.status}
                        </Badge>
                      </TableCell>
                      <TableCell className="text-slate-500 dark:text-slate-400">
                        {new Date(resume.created_at).toLocaleDateString()}
                      </TableCell>
                      <TableCell>
                        {analysis ? (
                          analysis.skills.length > 0 ? (
                            <div className="flex flex-wrap gap-1">
                              {analysis.skills.slice(0, 6).map((skill) => (
                                <Badge key={skill} variant="neutral">
                                  {skill}
                                </Badge>
                              ))}
                              {analysis.skills.length > 6 && (
                                <Badge variant="outline">
                                  +{analysis.skills.length - 6} more
                                </Badge>
                              )}
                            </div>
                          ) : (
                            <span className="text-xs text-slate-500 dark:text-slate-400">
                              No taxonomy skills detected
                            </span>
                          )
                        ) : (
                          <span className="text-xs text-slate-400">
                            Click inspect to extract
                          </span>
                        )}
                      </TableCell>
                      <TableCell>
                        <Button
                          size="sm"
                          variant="outline"
                          loading={analyzingId === resume.id}
                          onClick={() => handleInspectSkills(resume.id)}
                        >
                          {analyzingId === resume.id
                            ? "Inspecting..."
                            : "Inspect skills"}
                        </Button>
                      </TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          </div>
        )}
      </Card>
    </div>
  );
}

export default function ResumeIntelligencePage() {
  return (
    <RequireAuth allowedRoles={["student", "admin"]}>
      <ResumeIntelligenceContent />
    </RequireAuth>
  );
}
