"use client";

import { useEffect, useState } from "react";
import RequireAuth from "@/components/RequireAuth";
import { useAuth } from "@/lib/auth-context";
import {
  Alert,
  ButtonLink,
  Card,
  Spinner,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeaderCell,
  TableRow,
} from "@/components/ui";
import * as api from "@/lib/api";
import { ApiError, type AdminStatistics } from "@/lib/api";

function AdminDashboardContent() {
  const { user } = useAuth();
  const [statistics, setStatistics] = useState<AdminStatistics | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (user?.role !== "admin") {
      setLoading(false);
      return;
    }

    let cancelled = false;
    setLoading(true);
    setError(null);

    api
      .getAdminStatistics()
      .then((stats) => {
        if (!cancelled) setStatistics(stats);
      })
      .catch((err) => {
        if (!cancelled) {
          setError(
            err instanceof ApiError
              ? err.message
              : "Failed to load admin statistics."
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
          Admin Dashboard
        </h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          Platform overview, pending account approvals, and tenant management.
        </p>
      </Card>

      {error && <Alert tone="danger">{error}</Alert>}

      {loading ? (
        <div className="flex justify-center py-12">
          <Spinner />
        </div>
      ) : statistics ? (
        <>
          <div className="grid gap-4 md:grid-cols-2">
            <Card className="space-y-3">
              <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
                Organizations
              </h2>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableHeaderCell>Category</TableHeaderCell>
                    <TableHeaderCell>Count</TableHeaderCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  <TableRow>
                    <TableCell className="font-medium">Companies</TableCell>
                    <TableCell>{statistics.total_companies}</TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell className="font-medium">Colleges</TableCell>
                    <TableCell>{statistics.total_colleges}</TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell className="font-medium">Verified Organizations</TableCell>
                    <TableCell>{statistics.verified_organizations}</TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell className="font-semibold">Total Organizations</TableCell>
                    <TableCell className="font-semibold">
                      {statistics.total_organizations}
                    </TableCell>
                  </TableRow>
                </TableBody>
              </Table>
            </Card>

            <Card className="space-y-3">
              <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
                Users by Role
              </h2>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableHeaderCell>Role</TableHeaderCell>
                    <TableHeaderCell>Count</TableHeaderCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  <TableRow>
                    <TableCell className="font-medium">Students</TableCell>
                    <TableCell>{statistics.total_students}</TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell className="font-medium">Company Users</TableCell>
                    <TableCell>{statistics.total_company_users}</TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell className="font-medium">College Users</TableCell>
                    <TableCell>{statistics.total_college_users}</TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell className="font-medium">Admins</TableCell>
                    <TableCell>{statistics.total_admins}</TableCell>
                  </TableRow>
                  <TableRow>
                    <TableCell className="font-semibold">Total Users</TableCell>
                    <TableCell className="font-semibold">{statistics.total_users}</TableCell>
                  </TableRow>
                </TableBody>
              </Table>
            </Card>
          </div>

          <Card>
            <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
              Platform Activity
            </h2>
            <p className="mt-2 text-sm text-slate-600 dark:text-slate-300">
              Pending Approvals: <strong>{statistics.pending_approvals}</strong> ·
              Jobs Posted: <strong>{statistics.total_jobs}</strong> ·
              Resumes Uploaded: <strong>{statistics.total_resumes}</strong>
            </p>
          </Card>
        </>
      ) : null}

      <div className="grid gap-3 sm:grid-cols-3">
        <ButtonLink href="/admin/approvals" variant="primary" className="w-full">
          Pending Approvals →
        </ButtonLink>
        <ButtonLink href="/admin/users" variant="outline" className="w-full">
          User Management →
        </ButtonLink>
        <ButtonLink href="/admin/organizations" variant="outline" className="w-full">
          Organization Management →
        </ButtonLink>
      </div>
    </div>
  );
}

export default function AdminDashboardPage() {
  return (
    <RequireAuth allowedRoles={["admin"]}>
      <AdminDashboardContent />
    </RequireAuth>
  );
}
