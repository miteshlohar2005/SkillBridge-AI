"use client";

import { useEffect, useState } from "react";
import RequireAuth from "@/components/RequireAuth";
import { useAuth } from "@/lib/auth-context";
import {
  Alert,
  Badge,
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
import { ApiError, type CollegeProfile } from "@/lib/api";

function CollegeProfileContent() {
  const { user } = useAuth();
  const [profile, setProfile] = useState<CollegeProfile | null>(null);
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

    api
      .getCollegeProfile()
      .then((p) => {
        if (!cancelled) setProfile(p);
      })
      .catch((err) => {
        if (!cancelled) {
          setError(
            err instanceof ApiError ? err.message : "Failed to load college profile."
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
          College Profile
        </h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          Organization details and tenant-isolated institutional overview.
        </p>
      </Card>

      {error && <Alert tone="danger">{error}</Alert>}

      {loading ? (
        <div className="flex justify-center py-12">
          <Spinner />
        </div>
      ) : (
        <Card className="space-y-4">
          {!profile?.has_organization && (
            <Alert tone="warning">
              Your college account is not linked to an organization record yet. An
              administrator can link your account under Organization Management.
            </Alert>
          )}
          <Table>
            <TableHead>
              <TableRow>
                <TableHeaderCell>Field</TableHeaderCell>
                <TableHeaderCell>Value</TableHeaderCell>
              </TableRow>
            </TableHead>
            <TableBody>
              <TableRow>
                <TableCell className="font-medium">College Name</TableCell>
                <TableCell>{profile?.college_name || "Not linked"}</TableCell>
              </TableRow>
              <TableRow>
                <TableCell className="font-medium">Domain</TableCell>
                <TableCell>{profile?.domain || "Not specified"}</TableCell>
              </TableRow>
              <TableRow>
                <TableCell className="font-medium">Departments</TableCell>
                <TableCell>{profile?.department_count ?? 0}</TableCell>
              </TableRow>
              <TableRow>
                <TableCell className="font-medium">Cohorts</TableCell>
                <TableCell>{profile?.cohort_count ?? 0}</TableCell>
              </TableRow>
              <TableRow>
                <TableCell className="font-medium">Enrolled Students</TableCell>
                <TableCell>{profile?.student_count ?? 0}</TableCell>
              </TableRow>
              <TableRow>
                <TableCell className="font-medium">Verification</TableCell>
                <TableCell>
                  <Badge tone={profile?.is_verified ? "success" : "warning"}>
                    {profile?.is_verified ? "Verified" : "Pending"}
                  </Badge>
                </TableCell>
              </TableRow>
            </TableBody>
          </Table>
        </Card>
      )}

      <Card className="space-y-2">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
            Institutional Knowledge Base
          </h2>
          <Badge tone="warning">Upcoming · Phase 3 / 5</Badge>
        </div>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Tenant-isolated placement guide ingestion into Qdrant vector collections
          will be available in Phase 3 &amp; Phase 5.
        </p>
      </Card>

      <ButtonLink href="/college/dashboard" variant="secondary" className="w-full">
        Back to College Dashboard →
      </ButtonLink>
    </div>
  );
}

export default function CollegeProfilePage() {
  return (
    <RequireAuth allowedRoles={["college", "admin"]}>
      <CollegeProfileContent />
    </RequireAuth>
  );
}
