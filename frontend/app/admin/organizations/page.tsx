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
import { ApiError, type Organization } from "@/lib/api";

const PAGE_SIZE = 20;

function AdminOrganizationsContent() {
  const { user } = useAuth();
  const [organizations, setOrganizations] = useState<Organization[]>([]);
  const [page, setPage] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [verifyingId, setVerifyingId] = useState<number | null>(null);

  const loadOrganizations = useCallback(async (pageIndex: number) => {
    setLoading(true);
    setError(null);
    try {
      const list = await api.getAllOrganizations(pageIndex * PAGE_SIZE, PAGE_SIZE);
      setOrganizations(list);
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to load organizations."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (user?.role === "admin") {
      loadOrganizations(page);
    } else {
      setLoading(false);
    }
  }, [user, page, loadOrganizations]);

  async function handleVerify(orgId: number) {
    setVerifyingId(orgId);
    setError(null);
    try {
      const updated = await api.verifyOrganization(orgId);
      setOrganizations((prev) =>
        prev.map((org) => (org.id === orgId ? updated : org))
      );
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to verify organization."
      );
    } finally {
      setVerifyingId(null);
    }
  }

  return (
    <div className="space-y-6">
      <Card>
        <h1 className="text-xl font-semibold text-slate-900 dark:text-slate-100">
          Organization Management ({organizations.length})
        </h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          Manage companies and colleges registered on the platform.
        </p>
      </Card>

      {error && <Alert tone="danger">{error}</Alert>}

      {loading ? (
        <div className="flex justify-center py-12">
          <Spinner />
        </div>
      ) : organizations.length === 0 ? (
        <EmptyState
          title="No organizations found"
          description="No company or college organizations are registered yet."
        />
      ) : (
        <Table>
          <TableHead>
            <TableRow>
              <TableHeaderCell>Organization</TableHeaderCell>
              <TableHeaderCell>Type</TableHeaderCell>
              <TableHeaderCell>Domain</TableHeaderCell>
              <TableHeaderCell>Status</TableHeaderCell>
              <TableHeaderCell>Members</TableHeaderCell>
              <TableHeaderCell>Actions</TableHeaderCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {organizations.map((org) => (
              <TableRow key={org.id}>
                <TableCell className="font-medium text-slate-900 dark:text-slate-100">
                  {org.name}
                </TableCell>
                <TableCell className="capitalize">{org.type}</TableCell>
                <TableCell className="text-slate-500">
                  {org.domain || "—"}
                </TableCell>
                <TableCell>
                  <Badge tone={org.is_verified ? "success" : "warning"}>
                    {org.is_verified ? "Verified" : "Pending"}
                  </Badge>
                </TableCell>
                <TableCell>{org.member_count}</TableCell>
                <TableCell>
                  {!org.is_verified ? (
                    <Button
                      size="sm"
                      variant="secondary"
                      disabled={verifyingId === org.id}
                      onClick={() => handleVerify(org.id)}
                    >
                      {verifyingId === org.id ? "Verifying..." : "Verify"}
                    </Button>
                  ) : (
                    <span className="text-xs text-slate-400">Verified</span>
                  )}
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
          disabled={organizations.length < PAGE_SIZE || loading}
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

export default function AdminOrganizationsPage() {
  return (
    <RequireAuth allowedRoles={["admin"]}>
      <AdminOrganizationsContent />
    </RequireAuth>
  );
}
