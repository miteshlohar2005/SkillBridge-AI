"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import RequireAuth from "@/components/RequireAuth";
import { useAuth } from "@/lib/auth-context";
import { Badge, Button, ButtonLink, Card } from "@/components/ui";
import * as api from "@/lib/api";

const ROLE_PORTAL_HREF: Record<string, string> = {
  student: "/student/dashboard",
  company: "/company/dashboard",
  college: "/college/dashboard",
  admin: "/admin/dashboard",
};

function DashboardContent() {
  const { user } = useAuth();
  const isStudentOrAdmin = user?.role === "student" || user?.role === "admin";
  const portalHref = user ? ROLE_PORTAL_HREF[user.role] ?? "/student/dashboard" : "/dashboard";
  const [resumeCount, setResumeCount] = useState<number | null>(null);
  const [jobCount, setJobCount] = useState<number | null>(null);

  useEffect(() => {
    if (isStudentOrAdmin) {
      api.getResumes().then((r) => setResumeCount(r.length)).catch(() => setResumeCount(0));
    }
    api.getJobs().then((j) => setJobCount(j.length)).catch(() => setJobCount(0));
  }, [isStudentOrAdmin]);

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold text-slate-900">
            Welcome back{user ? `, ${user.full_name}` : ""}
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Here&apos;s a quick overview of your account.
          </p>
        </div>
        {user && (
          <div className="flex flex-wrap items-center gap-2">
            <Badge>{user.role}</Badge>
            <ButtonLink href={portalHref} size="sm">
              Open {user.role} portal →
            </ButtonLink>
          </div>
        )}
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {isStudentOrAdmin && (
          <Card>
            <p className="text-sm text-slate-500">Resumes uploaded</p>
            <p className="mt-2 text-3xl font-semibold text-slate-900">
              {resumeCount ?? "…"}
            </p>
            <Link href="/resumes">
              <Button variant="ghost" className="mt-4 px-0">
                Manage resumes →
              </Button>
            </Link>
          </Card>
        )}

        <Card>
          <p className="text-sm text-slate-500">Jobs available</p>
          <p className="mt-2 text-3xl font-semibold text-slate-900">
            {jobCount ?? "…"}
          </p>
          <Link href="/jobs">
            <Button variant="ghost" className="mt-4 px-0">
              Browse jobs →
            </Button>
          </Link>
        </Card>

        {isStudentOrAdmin && (
          <Card>
            <p className="text-sm text-slate-500">Market &amp; CV tools</p>
            <p className="mt-2 text-sm text-slate-700">
              Scan live jobs for high-ROI skills or tailor an ATS CV.
            </p>
            <div className="mt-4 flex flex-wrap gap-3">
              <Link href="/market">
                <Button variant="ghost" className="px-0">
                  Market scan →
                </Button>
              </Link>
              <Link href="/cv-builder">
                <Button variant="ghost" className="px-0">
                  CV builder →
                </Button>
              </Link>
            </div>
          </Card>
        )}
      </div>

      <Card>
        <h2 className="text-base font-semibold text-slate-900">
          How it works
        </h2>
        <ol className="mt-3 list-decimal space-y-2 pl-5 text-sm text-slate-600">
          <li>Upload a PDF resume on the Resumes page (students).</li>
          <li>Browse job postings on the Jobs page (companies publish postings).</li>
          <li>
            Open a job and run career analysis, AI advice, or the Career Assistant
            against your resume.
          </li>
        </ol>
      </Card>
    </div>
  );
}

export default function DashboardPage() {
  return (
    <RequireAuth>
      <DashboardContent />
    </RequireAuth>
  );
}
