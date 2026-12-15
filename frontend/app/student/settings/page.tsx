"use client";

import { FormEvent, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import RequireAuth from "@/components/RequireAuth";
import { useAuth } from "@/lib/auth-context";
import {
  Alert,
  Badge,
  Button,
  ButtonLink,
  Card,
  Input,
  Label,
  Spinner,
} from "@/components/ui";
import * as api from "@/lib/api";
import { ApiError } from "@/lib/api";

function StudentSettingsContent() {
  const { user, refreshUser, logout } = useAuth();
  const router = useRouter();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [saving, setSaving] = useState(false);
  const [deactivating, setDeactivating] = useState(false);
  const [success, setSuccess] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (user) {
      setFullName(user.full_name);
      setEmail(user.email);
    }
  }, [user]);

  async function handleSaveProfile(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSaving(true);
    setSuccess(null);
    setError(null);

    try {
      await api.updateProfile({
        full_name: fullName.trim(),
        email: email.trim(),
      });
      await refreshUser();
      setSuccess("Account details updated.");
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to update account details."
      );
    } finally {
      setSaving(false);
    }
  }

  async function handleDeactivate() {
    setDeactivating(true);
    setError(null);
    try {
      await api.deactivateAccount();
      logout();
      router.push("/login");
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Failed to deactivate account."
      );
      setDeactivating(false);
    }
  }

  function handleSignOut() {
    logout();
    router.push("/login");
  }

  if (!user) {
    return (
      <div className="flex justify-center py-12">
        <Spinner />
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold text-slate-900 dark:text-slate-100">
            Student Settings
          </h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Manage your account information and session controls.
          </p>
        </div>
        <ButtonLink href="/student/profile" variant="secondary" size="sm">
          View profile
        </ButtonLink>
      </div>

      {error && <Alert tone="danger">{error}</Alert>}
      {success && <Alert tone="success">{success}</Alert>}

      <Card>
        <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
          Account Information
        </h2>
        <form onSubmit={handleSaveProfile} className="mt-4 space-y-4">
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <Label>Full Name</Label>
              <Input
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                required
              />
            </div>
            <div>
              <Label>Email Address</Label>
              <Input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-3 pt-2">
            <div className="flex items-center gap-2 text-xs text-slate-500 dark:text-slate-400">
              <span>Role:</span>
              <Badge tone="neutral">{user.role}</Badge>
              <span>Status:</span>
              <Badge tone={user.approval_status === "approved" ? "success" : "warning"}>
                {user.approval_status}
              </Badge>
            </div>
            <Button type="submit" loading={saving}>
              {saving ? "Saving..." : "Save changes"}
            </Button>
          </div>
        </form>
      </Card>

      <Card>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
              Notification Preferences
            </h2>
            <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
              Scheduled job digests, mentor alerts, and consent visibility controls are planned for Phase 4/5.
            </p>
          </div>
          <Badge tone="warning">Upcoming (Phase 4/5)</Badge>
        </div>

        <div className="mt-4 space-y-3 opacity-75">
          {[
            "Job match notifications",
            "Skill gap recommendation alerts",
            "Company talent discovery consent opt-in",
          ].map((label) => (
            <div
              key={label}
              className="flex items-center justify-between rounded-lg border border-slate-200 px-4 py-3 dark:border-slate-800"
            >
              <span className="text-sm text-slate-700 dark:text-slate-300">
                {label}
              </span>
              <button
                type="button"
                role="switch"
                aria-checked={false}
                disabled
                className="rounded-full border border-slate-300 bg-slate-100 px-3 py-1 text-xs font-medium text-slate-500 disabled:cursor-not-allowed dark:border-slate-700 dark:bg-slate-800 dark:text-slate-400"
              >
                Off (Upcoming)
              </button>
            </div>
          ))}
        </div>
      </Card>

      <Card>
        <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
          Session &amp; Account Lifecycle
        </h2>
        <div className="mt-4 flex flex-wrap items-center justify-between gap-4">
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Sign out of your current session or deactivate your student account.
          </p>
          <div className="flex flex-wrap gap-3">
            <Button variant="secondary" onClick={handleSignOut}>
              Sign out
            </Button>
            <Button
              variant="destructive"
              loading={deactivating}
              onClick={handleDeactivate}
            >
              {deactivating ? "Deactivating..." : "Deactivate account"}
            </Button>
          </div>
        </div>
      </Card>
    </div>
  );
}

export default function StudentSettingsPage() {
  return (
    <RequireAuth allowedRoles={["student", "admin"]}>
      <StudentSettingsContent />
    </RequireAuth>
  );
}
