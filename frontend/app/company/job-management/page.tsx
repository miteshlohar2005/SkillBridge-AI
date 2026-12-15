"use client";

import { FormEvent, useCallback, useEffect, useState } from "react";
import RequireAuth from "@/components/RequireAuth";
import { useAuth } from "@/lib/auth-context";
import {
  Alert,
  Badge,
  Button,
  ButtonLink,
  Card,
  EmptyState,
  Input,
  Label,
  Spinner,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeaderCell,
  TableRow,
  Textarea,
} from "@/components/ui";
import * as api from "@/lib/api";
import { ApiError, type Job } from "@/lib/api";

const emptyForm = {
  title: "",
  company: "",
  location: "",
  experience_required: "",
  required_skills: "",
  description: "",
  visibility: "public" as "public" | "college_exclusive",
};

function CompanyJobManagementContent() {
  const { user } = useAuth();
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(emptyForm);
  const [submitting, setSubmitting] = useState(false);
  const [busyJobId, setBusyJobId] = useState<number | null>(null);

  const loadJobs = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const list = await api.getCompanyJobs();
      setJobs(list);
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to load company jobs."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (user?.role === "company" || user?.role === "admin") {
      loadJobs();
    } else {
      setLoading(false);
    }
  }, [user, loadJobs]);

  async function handleCreate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      await api.createJob({
        title: form.title,
        company: form.company,
        description: form.description,
        location: form.location || undefined,
        experience_required: form.experience_required || undefined,
        required_skills: form.required_skills || undefined,
        visibility: form.visibility,
      });
      setForm(emptyForm);
      setShowForm(false);
      await loadJobs();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to create job.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleToggleStatus(job: Job) {
    const nextStatus = job.status === "open" ? "closed" : "open";
    setBusyJobId(job.id);
    setError(null);
    try {
      const updated = await api.updateJob(job.id, { status: nextStatus });
      setJobs((prev) => prev.map((item) => (item.id === job.id ? updated : item)));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to update job.");
    } finally {
      setBusyJobId(null);
    }
  }

  async function handleDelete(jobId: number) {
    setBusyJobId(jobId);
    setError(null);
    try {
      await api.deleteJob(jobId);
      setJobs((prev) => prev.filter((item) => item.id !== jobId));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to delete job.");
    } finally {
      setBusyJobId(null);
    }
  }

  return (
    <div className="space-y-6">
      <Card className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold text-slate-900 dark:text-slate-100">
            Job Management ({jobs.length})
          </h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Create, close, or remove job postings owned by your company.
          </p>
        </div>
        <Button onClick={() => setShowForm((s) => !s)}>
          {showForm ? "Cancel" : "Create Job Posting"}
        </Button>
      </Card>

      {error && <Alert tone="danger">{error}</Alert>}

      {showForm && (
        <Card>
          <form onSubmit={handleCreate} className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <Label>Job Title</Label>
                <Input
                  value={form.title}
                  onChange={(e) => setForm({ ...form, title: e.target.value })}
                  required
                  minLength={2}
                />
              </div>
              <div>
                <Label>Company</Label>
                <Input
                  value={form.company}
                  onChange={(e) => setForm({ ...form, company: e.target.value })}
                  required
                  minLength={2}
                />
              </div>
              <div>
                <Label>Location</Label>
                <Input
                  value={form.location}
                  onChange={(e) => setForm({ ...form, location: e.target.value })}
                />
              </div>
              <div>
                <Label>Visibility</Label>
                <select
                  className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 dark:border-slate-700 dark:bg-slate-950 dark:text-slate-100"
                  value={form.visibility}
                  onChange={(e) =>
                    setForm({
                      ...form,
                      visibility: e.target.value as "public" | "college_exclusive",
                    })
                  }
                >
                  <option value="public">Public</option>
                  <option value="college_exclusive">College Exclusive</option>
                </select>
              </div>
            </div>
            <div>
              <Label>Required Skills (comma-separated)</Label>
              <Input
                value={form.required_skills}
                onChange={(e) =>
                  setForm({ ...form, required_skills: e.target.value })
                }
                placeholder="Python, FastAPI, PostgreSQL"
              />
            </div>
            <div>
              <Label>Description</Label>
              <Textarea
                value={form.description}
                onChange={(e) =>
                  setForm({ ...form, description: e.target.value })
                }
                rows={4}
                required
                minLength={10}
              />
            </div>
            <Button type="submit" loading={submitting}>
              {submitting ? "Publishing..." : "Publish Job"}
            </Button>
          </form>
        </Card>
      )}

      {loading ? (
        <div className="flex justify-center py-12">
          <Spinner />
        </div>
      ) : jobs.length === 0 ? (
        <EmptyState
          title="No company jobs found"
          description="Create a job posting above to start hiring."
        />
      ) : (
        <Table>
          <TableHead>
            <TableRow>
              <TableHeaderCell>Title</TableHeaderCell>
              <TableHeaderCell>Company</TableHeaderCell>
              <TableHeaderCell>Visibility</TableHeaderCell>
              <TableHeaderCell>Status</TableHeaderCell>
              <TableHeaderCell>Actions</TableHeaderCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {jobs.map((job) => (
              <TableRow key={job.id}>
                <TableCell className="font-medium text-slate-900 dark:text-slate-100">
                  {job.title}
                </TableCell>
                <TableCell>{job.company}</TableCell>
                <TableCell>{job.visibility || "public"}</TableCell>
                <TableCell>
                  <Badge tone={job.status === "open" ? "success" : "neutral"}>
                    {job.status || "open"}
                  </Badge>
                </TableCell>
                <TableCell>
                  <div className="flex flex-wrap gap-2">
                    <ButtonLink href={`/jobs/${job.id}`} variant="ghost" size="sm">
                      View
                    </ButtonLink>
                    <Button
                      size="sm"
                      variant="secondary"
                      disabled={busyJobId === job.id}
                      onClick={() => handleToggleStatus(job)}
                    >
                      {job.status === "open" ? "Close" : "Reopen"}
                    </Button>
                    <Button
                      size="sm"
                      variant="destructive"
                      disabled={busyJobId === job.id}
                      onClick={() => handleDelete(job.id)}
                    >
                      Delete
                    </Button>
                  </div>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      )}

      <div className="grid gap-3 sm:grid-cols-2">
        <ButtonLink href="/company/dashboard" variant="secondary" className="w-full">
          Back to Company Dashboard →
        </ButtonLink>
        <ButtonLink
          href="/company/talent-discovery"
          variant="outline"
          className="w-full"
        >
          Talent Discovery →
        </ButtonLink>
      </div>
    </div>
  );
}

export default function CompanyJobManagementPage() {
  return (
    <RequireAuth allowedRoles={["company", "admin"]}>
      <CompanyJobManagementContent />
    </RequireAuth>
  );
}
