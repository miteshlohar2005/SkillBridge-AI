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
} from "@/components/ui";
import * as api from "@/lib/api";
import { ApiError, type CollegeCohort } from "@/lib/api";

function CollegeStudentCohortsContent() {
  const { user } = useAuth();
  const [cohorts, setCohorts] = useState<CollegeCohort[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [showForm, setShowForm] = useState(false);
  const [name, setName] = useState("");
  const [department, setDepartment] = useState("");
  const [graduationYear, setGraduationYear] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const loadCohorts = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const list = await api.getCollegeCohortsDetail();
      setCohorts(list);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to load cohorts.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (user?.role === "college" || user?.role === "admin") {
      loadCohorts();
    } else {
      setLoading(false);
    }
  }, [user, loadCohorts]);

  async function handleCreate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      await api.createCollegeCohort({
        name,
        department: department || undefined,
        graduation_year: graduationYear ? Number(graduationYear) : undefined,
      });
      setName("");
      setDepartment("");
      setGraduationYear("");
      setShowForm(false);
      await loadCohorts();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to create cohort.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="space-y-6">
      <Card className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold text-slate-900 dark:text-slate-100">
            Student Cohorts ({cohorts.length})
          </h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Manage student cohorts by graduation year and department.
          </p>
        </div>
        <Button onClick={() => setShowForm((s) => !s)}>
          {showForm ? "Cancel" : "Add Cohort"}
        </Button>
      </Card>

      {error && <Alert tone="danger">{error}</Alert>}

      {showForm && (
        <Card>
          <form onSubmit={handleCreate} className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-3">
              <div>
                <Label>Cohort Name</Label>
                <Input
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="e.g. Class of 2027"
                  required
                  minLength={2}
                />
              </div>
              <div>
                <Label>Department</Label>
                <Input
                  value={department}
                  onChange={(e) => setDepartment(e.target.value)}
                  placeholder="e.g. Computer Science"
                />
              </div>
              <div>
                <Label>Graduation Year</Label>
                <Input
                  type="number"
                  min={1950}
                  max={2100}
                  value={graduationYear}
                  onChange={(e) => setGraduationYear(e.target.value)}
                  placeholder="2027"
                />
              </div>
            </div>
            <Button type="submit" loading={submitting}>
              {submitting ? "Creating..." : "Create Cohort"}
            </Button>
          </form>
        </Card>
      )}

      {loading ? (
        <div className="flex justify-center py-12">
          <Spinner />
        </div>
      ) : cohorts.length === 0 ? (
        <EmptyState
          title="No cohorts found"
          description="Create a cohort to organize students by graduation year."
        />
      ) : (
        <Table>
          <TableHead>
            <TableRow>
              <TableHeaderCell>Cohort</TableHeaderCell>
              <TableHeaderCell>Graduation Year</TableHeaderCell>
              <TableHeaderCell>Department</TableHeaderCell>
              <TableHeaderCell>Students</TableHeaderCell>
              <TableHeaderCell>Status</TableHeaderCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {cohorts.map((cohort) => (
              <TableRow key={cohort.id}>
                <TableCell className="font-medium text-slate-900 dark:text-slate-100">
                  {cohort.name}
                </TableCell>
                <TableCell>{cohort.graduation_year ?? "—"}</TableCell>
                <TableCell>{cohort.department || "—"}</TableCell>
                <TableCell>{cohort.student_count}</TableCell>
                <TableCell>
                  <Badge tone={cohort.is_active ? "success" : "neutral"}>
                    {cohort.is_active ? "Active" : "Inactive"}
                  </Badge>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      )}

      <ButtonLink href="/college/dashboard" variant="secondary" className="w-full">
        Back to College Dashboard →
      </ButtonLink>
    </div>
  );
}

export default function CollegeStudentCohortsPage() {
  return (
    <RequireAuth allowedRoles={["college", "admin"]}>
      <CollegeStudentCohortsContent />
    </RequireAuth>
  );
}
