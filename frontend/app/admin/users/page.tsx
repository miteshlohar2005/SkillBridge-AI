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

const PAGE_SIZE = 20;

function AdminUsersContent() {
  const { user } = useAuth();
  const [users, setUsers] = useState<User[]>([]);
  const [page, setPage] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadUsers = useCallback(async (pageIndex: number) => {
    setLoading(true);
    setError(null);
    try {
      const list = await api.getAllUsers(pageIndex * PAGE_SIZE, PAGE_SIZE);
      setUsers(list);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to load users.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (user?.role === "admin") {
      loadUsers(page);
    } else {
      setLoading(false);
    }
  }, [user, page, loadUsers]);

  return (
    <div className="space-y-6">
      <Card>
        <h1 className="text-xl font-semibold text-slate-900 dark:text-slate-100">
          User Management ({users.length})
        </h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          Directory of platform users, assigned roles, and approval status.
        </p>
      </Card>

      {error && <Alert tone="danger">{error}</Alert>}

      {loading ? (
        <div className="flex justify-center py-12">
          <Spinner />
        </div>
      ) : users.length === 0 ? (
        <EmptyState title="No users found" description="No user records on this page." />
      ) : (
        <Table>
          <TableHead>
            <TableRow>
              <TableHeaderCell>Name</TableHeaderCell>
              <TableHeaderCell>Email</TableHeaderCell>
              <TableHeaderCell>Role</TableHeaderCell>
              <TableHeaderCell>Organization</TableHeaderCell>
              <TableHeaderCell>Approval</TableHeaderCell>
              <TableHeaderCell>Active</TableHeaderCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {users.map((item) => (
              <TableRow key={item.id}>
                <TableCell className="font-medium text-slate-900 dark:text-slate-100">
                  {item.full_name}
                </TableCell>
                <TableCell className="text-slate-600 dark:text-slate-300">
                  {item.email}
                </TableCell>
                <TableCell className="capitalize">{item.role}</TableCell>
                <TableCell className="text-slate-500">
                  {item.organization_name || "—"}
                </TableCell>
                <TableCell>
                  <Badge
                    tone={
                      item.approval_status === "approved"
                        ? "success"
                        : item.approval_status === "rejected"
                          ? "danger"
                          : "warning"
                    }
                  >
                    {item.approval_status}
                  </Badge>
                </TableCell>
                <TableCell>
                  <Badge tone={item.is_active ? "success" : "neutral"}>
                    {item.is_active ? "Active" : "Inactive"}
                  </Badge>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      )}

      <div className="flex items-center justify-between">
        <Button
          variant="outline"
          size="sm"
          disabled={page === 0 || loading}
          onClick={() => setPage((p) => Math.max(0, p - 1))}
        >
          ← Previous
        </Button>
        <span className="text-xs text-slate-500">Page {page + 1}</span>
        <Button
          variant="outline"
          size="sm"
          disabled={users.length < PAGE_SIZE || loading}
          onClick={() => setPage((p) => p + 1)}
        >
          Next →
        </Button>
      </div>

      <ButtonLink href="/admin/dashboard" variant="secondary" className="w-full">
        Back to Admin Dashboard →
      </ButtonLink>
    </div>
  );
}

export default function AdminUsersPage() {
  return (
    <RequireAuth allowedRoles={["admin"]}>
      <AdminUsersContent />
    </RequireAuth>
  );
}
