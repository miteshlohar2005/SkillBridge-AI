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
import { ApiError, type CompanyProfile } from "@/lib/api";

function CompanyProfileContent() {
  const { user } = useAuth();
  const [profile, setProfile] = useState<CompanyProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!user || (user.role !== "company" && user.role !== "admin")) {
      setLoading(false);
      return;
    }

    let cancelled = false;
    setLoading(true);
    setError(null);

    api
      .getCompanyProfile()
      .then((p) => {
        if (!cancelled) setProfile(p);
      })
      .catch((err) => {
        if (!cancelled) {
          setError(
            err instanceof ApiError ? err.message : "Failed to load company profile."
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
          Company Profile
        </h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          Organization verification status and hiring summary.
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
              Your company account is not linked to an organization entity yet.
              Jobs you create are still scoped to your account ownership.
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
                <TableCell className="font-medium">Company Name</TableCell>
                <TableCell>{profile?.company_name || "Not linked"}</TableCell>
              </TableRow>
              <TableRow>
                <TableCell className="font-medium">Domain</TableCell>
                <TableCell>{profile?.domain || "Not specified"}</TableCell>
              </TableRow>
              <TableRow>
                <TableCell className="font-medium">Total Job Postings</TableCell>
                <TableCell>{profile?.job_count ?? 0}</TableCell>
              </TableRow>
              <TableRow>
                <TableCell className="font-medium">Open Postings</TableCell>
                <TableCell>{profile?.open_job_count ?? 0}</TableCell>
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

      <ButtonLink href="/company/dashboard" variant="secondary" className="w-full">
        Back to Company Dashboard →
      </ButtonLink>
    </div>
  );
}

export default function CompanyProfilePage() {
  return (
    <RequireAuth allowedRoles={["company", "admin"]}>
      <CompanyProfileContent />
    </RequireAuth>
  );
}
