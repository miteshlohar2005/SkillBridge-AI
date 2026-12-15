"use client";

import { useCallback, useEffect, useState } from "react";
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
import { ApiError, type User } from "@/lib/api";

function AdminApprovalsContent() {
  const { user } = useAuth();
  const [approvals, setApprovals] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<number | null>(null);

  const loadApprovals = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const list = await api.getPendingApprovals();
      setApprovals(list);
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to load pending approvals."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (user?.role === "admin") {
      loadApprovals();
    } else {
      setLoading(false);
    }
  }, [user, loadApprovals]);

  async function handleApprove(userId: number) {
    setBusyId(userId);
    setError(null);
    try {
      await api.approvePendingUser(userId);
      setApprovals((prev) => prev.filter((item) => item.id !== userId));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to approve user.");
    } finally {
      setBusyId(null);
    }
  }

  async function handleReject(userId: number) {
    setBusyId(userId);
    setError(null);
    try {
      await api.rejectPendingUser(userId);
      setApprovals((prev) => prev.filter((item) => item.id !== userId));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to reject user.");
    } finally {
      setBusyId(null);
    }
  }

  return (
    <div className="space-y-6">
      <Card>
        <h1 className="text-xl font-semibold text-slate-900 dark:text-slate-100">
          Pending Account Approvals ({approvals.length})
        </h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          Review and approve or reject company and college registration requests.
        </p>
      </Card>

      {error && <Alert tone="danger">{error}</Alert>}

      {loading ? (
        <div className="flex justify-center py-12">
          <Spinner />
        </div>
      ) : approvals.length === 0 ? (
        <EmptyState
          title="No pending approvals"
          description="All company and college registrations have been reviewed."
        />
      ) : (
        <Table>
          <TableHead>
            <TableRow>
              <TableHeaderCell>Applicant</TableHeaderCell>
              <TableHeaderCell>Email</TableHeaderCell>
              <TableHeaderCell>Role</TableHeaderCell>
              <TableHeaderCell>Status</TableHeaderCell>
              <TableHeaderCell>Actions</TableHeaderCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {approvals.map((item) => (
              <TableRow key={item.id}>
                <TableCell className="font-medium text-slate-900 dark:text-slate-100">
                  {item.full_name}
                </TableCell>
                <TableCell className="text-slate-600 dark:text-slate-300">
                  {item.email}
                </TableCell>
                <TableCell className="capitalize">{item.role}</TableCell>
                <TableCell>
                  <Badge tone="warning">{item.approval_status}</Badge>
                </TableCell>
                <TableCell>
                  <div className="flex flex-wrap gap-2">
                    <Button
                      size="sm"
                      variant="primary"
                      disabled={busyId === item.id}
                      onClick={() => handleApprove(item.id)}
                    >
                      Approve
                    </Button>
                    <Button
                      size="sm"
                      variant="destructive"
                      disabled={busyId === item.id}
                      onClick={() => handleReject(item.id)}
                    >
                      Reject
                    </Button>
                  </div>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      )}

      <ButtonLink href="/admin/dashboard" variant="secondary" className="w-full">
        Back to Admin Dashboard →
      </ButtonLink>
    </div>
  );
}

export default function AdminApprovalsPage() {
  return (
    <RequireAuth allowedRoles={["admin"]}>
      <AdminApprovalsContent />
    </RequireAuth>
  );
}
