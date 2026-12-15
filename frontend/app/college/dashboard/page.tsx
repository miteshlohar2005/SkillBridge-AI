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
import {
  ApiError,
  type CollegeCohort,
  type CollegeProfile,
  type CollegeStudent,
} from "@/lib/api";

function CollegeDashboardContent() {
  const { user } = useAuth();
  const [profile, setProfile] = useState<CollegeProfile | null>(null);
  const [cohorts, setCohorts] = useState<CollegeCohort[]>([]);
  const [students, setStudents] = useState<CollegeStudent[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!user || (user.role !== "college" && user.role !== "admin")) {
      setLoading(false);
      return;
    }

    let cancelled = false;
    setLoading(true);
    setError(null);

    Promise.all([
      api.getCollegeProfile(),
      api.getCollegeCohorts(),
      api.getCollegeStudents(),
    ])
      .then(([p, c, s]) => {
        if (cancelled) return;
        setProfile(p);
        setCohorts(c);
        setStudents(s);
      })
      .catch((err) => {
        if (!cancelled) {
          setError(
            err instanceof ApiError
              ? err.message
              : "Failed to load college dashboard."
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
          College &amp; Placement Dashboard
        </h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          Welcome{user ? `, ${user.full_name}` : ""}. Manage student cohorts,
          departments, and placement readiness within your college tenant.
        </p>
      </Card>

      {error && <Alert tone="danger">{error}</Alert>}

      {loading ? (
        <div className="flex justify-center py-12">
          <Spinner />
        </div>
      ) : (
        <>
          {profile && !profile.has_organization && (
            <Alert tone="warning">
              Your college account is not linked to an organization yet. No cross-tenant
              records are visible until an administrator links your college organization.
            </Alert>
          )}

          <div className="grid gap-4 sm:grid-cols-3">
            <Card>
              <p className="text-xs uppercase tracking-wide text-slate-500">
                Cohorts
              </p>
              <p className="mt-1 text-2xl font-semibold text-slate-900 dark:text-slate-100">
                {cohorts.length}
              </p>
            </Card>
            <Card>
              <p className="text-xs uppercase tracking-wide text-slate-500">
                Departments
              </p>
              <p className="mt-1 text-2xl font-semibold text-slate-900 dark:text-slate-100">
                {profile?.department_count ?? 0}
              </p>
            </Card>
            <Card>
              <p className="text-xs uppercase tracking-wide text-slate-500">
                Enrolled Students
              </p>
              <p className="mt-1 text-2xl font-semibold text-slate-900 dark:text-slate-100">
                {students.length}
              </p>
            </Card>
          </div>

          <Card className="space-y-4">
            <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
              College Cohorts ({cohorts.length})
            </h2>
            {cohorts.length === 0 ? (
              <EmptyState
                title="No cohorts yet"
                description="Create cohorts in the Student Cohorts view to group graduating batches."
              />
            ) : (
              <Table>
                <TableHead>
                  <TableRow>
                    <TableHeaderCell>Cohort</TableHeaderCell>
                    <TableHeaderCell>Department</TableHeaderCell>
                    <TableHeaderCell>Graduation Year</TableHeaderCell>
                    <TableHeaderCell>Students</TableHeaderCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {cohorts.map((cohort) => (
                    <TableRow key={cohort.id}>
                      <TableCell className="font-medium text-slate-900 dark:text-slate-100">
                        {cohort.name}
                      </TableCell>
                      <TableCell>{cohort.department || "—"}</TableCell>
                      <TableCell>{cohort.graduation_year ?? "—"}</TableCell>
                      <TableCell>{cohort.student_count}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            )}
          </Card>

          <Card className="space-y-4">
            <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
              Authorized College Students ({students.length})
            </h2>
            {students.length === 0 ? (
              <EmptyState
                title="No students in this college"
                description="Students assigned to your college organization will appear here."
              />
            ) : (
              <Table>
                <TableHead>
                  <TableRow>
                    <TableHeaderCell>Student</TableHeaderCell>
                    <TableHeaderCell>Top Skills</TableHeaderCell>
                    <TableHeaderCell>Status</TableHeaderCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {students.map((student) => (
                    <TableRow key={student.id}>
                      <TableCell className="font-medium text-slate-900 dark:text-slate-100">
                        {student.full_name}
                      </TableCell>
                      <TableCell>
                        {student.skills.length > 0
                          ? student.skills.slice(0, 4).join(", ")
                          : "—"}
                      </TableCell>
                      <TableCell>
                        <Badge
                          tone={
                            student.approval_status === "approved"
                              ? "success"
                              : "warning"
                          }
                        >
                          {student.approval_status}
                        </Badge>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            )}
          </Card>
        </>
      )}

      <div className="grid gap-3 sm:grid-cols-3">
        <ButtonLink
          href="/college/student-cohorts"
          variant="primary"
          className="w-full"
        >
          Manage Cohorts →
        </ButtonLink>
        <ButtonLink
          href="/college/departments"
          variant="outline"
          className="w-full"
        >
          Manage Departments →
        </ButtonLink>
        <ButtonLink
          href="/college/college-profile"
          variant="outline"
          className="w-full"
        >
          College Profile →
        </ButtonLink>
      </div>
    </div>
  );
}

export default function CollegeDashboardPage() {
  return (
    <RequireAuth allowedRoles={["college", "admin"]}>
      <CollegeDashboardContent />
    </RequireAuth>
  );
}
