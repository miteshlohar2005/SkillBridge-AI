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
import { ApiError, type Resume } from "@/lib/api";

function AtsCvBuilderContent() {
  const { user } = useAuth();
  const [resumes, setResumes] = useState<Resume[]>([]);
  const [selectedResume, setSelectedResume] = useState<Resume | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!user || (user.role !== "student" && user.role !== "admin")) {
      setLoading(false);
      return;
    }

    let cancelled = false;
    setLoading(true);
    setError(null);

    api
      .getResumes()
      .then((list) => {
        if (!cancelled) setResumes(list);
      })
      .catch((err) => {
        if (!cancelled) {
          setError(
            err instanceof ApiError ? err.message : "Failed to load resumes."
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
          ATS CV Builder ({resumes.length} resumes)
        </h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          Select an uploaded resume and launch the provenance-verified ATS CV builder.
        </p>
      </Card>

      {error && <Alert tone="danger">{error}</Alert>}

      {loading ? (
        <div className="flex justify-center py-12">
          <Spinner />
        </div>
      ) : resumes.length === 0 ? (
        <EmptyState
          title="No resumes uploaded"
          description="Upload a PDF resume first so the ATS CV builder can tailor it."
          action={
            <ButtonLink href="/resumes" variant="primary" size="sm">
              Upload Resume →
            </ButtonLink>
          }
        />
      ) : (
        <Table>
          <TableHead>
            <TableRow>
              <TableHeaderCell>Resume</TableHeaderCell>
              <TableHeaderCell>Uploaded</TableHeaderCell>
              <TableHeaderCell>Status</TableHeaderCell>
              <TableHeaderCell>Actions</TableHeaderCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {resumes.map((resume) => (
              <TableRow key={resume.id}>
                <TableCell className="font-medium text-slate-900 dark:text-slate-100">
                  {resume.original_filename}
                </TableCell>
                <TableCell>
                  {new Date(resume.created_at).toLocaleDateString()}
                </TableCell>
                <TableCell>
                  <Badge
                    tone={
                      resume.status.toLowerCase() === "processed"
                        ? "success"
                        : "warning"
                    }
                  >
                    {resume.status.toLowerCase()}
                  </Badge>
                </TableCell>
                <TableCell>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => setSelectedResume(resume)}
                  >
                    Select →
                  </Button>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      )}

      {selectedResume && (
        <Card className="space-y-3">
          <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
            Ready to tailor: {selectedResume.original_filename}
          </h2>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            The ATS CV Builder aligns your real experience with any target job
            description using the canonical 55-skill taxonomy and provenance checks,
            then exports ATS-clean PDF and DOCX files.
          </p>
          <div className="flex flex-wrap gap-3">
            <ButtonLink href="/cv-builder" variant="primary">
              Open Full ATS CV Builder →
            </ButtonLink>
            <Button variant="outline" onClick={() => setSelectedResume(null)}>
              Cancel
            </Button>
          </div>
        </Card>
      )}

      <div className="grid gap-3 sm:grid-cols-2">
        <ButtonLink href="/resumes" variant="outline" className="w-full">
          Manage Resumes →
        </ButtonLink>
        <ButtonLink href="/student/skills" variant="outline" className="w-full">
          View My Skills →
        </ButtonLink>
      </div>
    </div>
  );
}

export default function AtsCvBuilderPage() {
  return (
    <RequireAuth allowedRoles={["student", "admin"]}>
      <AtsCvBuilderContent />
    </RequireAuth>
  );
}
