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
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeaderCell,
  TableRow,
} from "@/components/ui";
import * as api from "@/lib/api";
import { ApiError, type Job, type StudentJobMatch } from "@/lib/api";

function JobOpportunitiesContent() {
  const { user } = useAuth();
  const [jobs, setJobs] = useState<Job[]>([]);
  const [matchesByJobId, setMatchesByJobId] = useState<
    Record<number, StudentJobMatch>
  >({});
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

    Promise.all([api.getJobs(), api.getMyJobMatches()])
      .then(([jobList, matchList]) => {
        if (cancelled) return;
        setJobs(jobList);
        const map: Record<number, StudentJobMatch> = {};
        for (const match of matchList) {
          map[match.job_id] = match;
        }
        setMatchesByJobId(map);
      })
      .catch((err) => {
        if (!cancelled) {
          setError(
            err instanceof ApiError
              ? err.message
              : "Failed to load job opportunities."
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
          Job Opportunities ({jobs.length})
        </h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          Open job postings matched deterministically against your uploaded resume
          skills.
        </p>
      </Card>

      {error && <Alert tone="danger">{error}</Alert>}

      {loading ? (
        <div className="flex justify-center py-12">
          <Spinner />
        </div>
      ) : jobs.length === 0 ? (
        <EmptyState
          title="No jobs posted yet"
          description="Check back soon or run a live Market Scan for real-time postings."
          action={
            <ButtonLink href="/market" variant="primary" size="sm">
              Run Market Scan →
            </ButtonLink>
          }
        />
      ) : (
        <Table>
          <TableHead>
            <TableRow>
              <TableHeaderCell>Title</TableHeaderCell>
              <TableHeaderCell>Company</TableHeaderCell>
              <TableHeaderCell>Location</TableHeaderCell>
              <TableHeaderCell>Required Skills</TableHeaderCell>
              <TableHeaderCell>Match</TableHeaderCell>
              <TableHeaderCell>Action</TableHeaderCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {jobs.map((job) => {
              const match = matchesByJobId[job.id];
              return (
                <TableRow key={job.id}>
                  <TableCell className="font-medium text-slate-900 dark:text-slate-100">
                    {job.title}
                  </TableCell>
                  <TableCell>{job.company}</TableCell>
                  <TableCell>{job.location || "Remote"}</TableCell>
                  <TableCell className="max-w-xs truncate">
                    {job.required_skills || "—"}
                  </TableCell>
                  <TableCell>
                    {match ? (
                      <Badge tone={match.match_score >= 60 ? "success" : "warning"}>
                        {Math.round(match.match_score)}%
                      </Badge>
                    ) : (
                      <Badge tone="neutral">Upload resume</Badge>
                    )}
                  </TableCell>
                  <TableCell>
                    <ButtonLink href={`/jobs/${job.id}`} variant="ghost" size="sm">
                      Analyze →
                    </ButtonLink>
                  </TableCell>
                </TableRow>
              );
            })}
          </TableBody>
        </Table>
      )}

      <div className="grid gap-3 sm:grid-cols-2">
        <ButtonLink href="/student/skills" variant="primary" className="w-full">
          Improve My Skills →
        </ButtonLink>
        <ButtonLink href="/resumes" variant="outline" className="w-full">
          Update My Resume →
        </ButtonLink>
      </div>
    </div>
  );
}

export default function JobOpportunitiesPage() {
  return (
    <RequireAuth allowedRoles={["student", "admin"]}>
      <JobOpportunitiesContent />
    </RequireAuth>
  );
}
