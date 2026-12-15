"use client";

import { FormEvent, useCallback, useEffect, useState } from "react";
import RequireAuth from "@/components/RequireAuth";
import { useAuth } from "@/lib/auth-context";
import {
  Alert,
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
import { ApiError, type CollegeDepartment } from "@/lib/api";

function CollegeDepartmentsContent() {
  const { user } = useAuth();
  const [departments, setDepartments] = useState<CollegeDepartment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [showForm, setShowForm] = useState(false);
  const [name, setName] = useState("");
  const [code, setCode] = useState("");
  const [description, setDescription] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const loadDepartments = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const list = await api.getCollegeDepartments();
      setDepartments(list);
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to load departments."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (user?.role === "college" || user?.role === "admin") {
      loadDepartments();
    } else {
      setLoading(false);
    }
  }, [user, loadDepartments]);

  async function handleCreate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      await api.createCollegeDepartment({
        name,
        code: code || undefined,
        description: description || undefined,
      });
      setName("");
      setCode("");
      setDescription("");
      setShowForm(false);
      await loadDepartments();
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to create department."
      );
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="space-y-6">
      <Card className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold text-slate-900 dark:text-slate-100">
            Departments ({departments.length})
          </h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Academic departments isolated to your college organization.
          </p>
        </div>
        <Button onClick={() => setShowForm((s) => !s)}>
          {showForm ? "Cancel" : "Add Department"}
        </Button>
      </Card>

      {error && <Alert tone="danger">{error}</Alert>}

      {showForm && (
        <Card>
          <form onSubmit={handleCreate} className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <Label>Department Name</Label>
                <Input
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                  minLength={2}
                />
              </div>
              <div>
                <Label>Code</Label>
                <Input
                  value={code}
                  onChange={(e) => setCode(e.target.value)}
                  placeholder="e.g. CSE"
                />
              </div>
            </div>
            <div>
              <Label>Description</Label>
              <Textarea
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                rows={3}
              />
            </div>
            <Button type="submit" loading={submitting}>
              {submitting ? "Creating..." : "Create Department"}
            </Button>
          </form>
        </Card>
      )}

      {loading ? (
        <div className="flex justify-center py-12">
          <Spinner />
        </div>
      ) : departments.length === 0 ? (
        <EmptyState
          title="No departments yet"
          description="Add a department once your college organization is linked."
        />
      ) : (
        <Table>
          <TableHead>
            <TableRow>
              <TableHeaderCell>Name</TableHeaderCell>
              <TableHeaderCell>Code</TableHeaderCell>
              <TableHeaderCell>Description</TableHeaderCell>
              <TableHeaderCell>Students</TableHeaderCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {departments.map((dept) => (
              <TableRow key={dept.id}>
                <TableCell className="font-medium text-slate-900 dark:text-slate-100">
                  {dept.name}
                </TableCell>
                <TableCell>{dept.code || "—"}</TableCell>
                <TableCell className="max-w-md truncate">
                  {dept.description || "—"}
                </TableCell>
                <TableCell>{dept.student_count}</TableCell>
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

export default function CollegeDepartmentsPage() {
  return (
    <RequireAuth allowedRoles={["college", "admin"]}>
      <CollegeDepartmentsContent />
    </RequireAuth>
  );
}
