"use client";

import { FormEvent, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import RequireAuth from "@/components/RequireAuth";
import { useAuth } from "@/lib/auth-context";
import { Alert, Badge, Button, Card, Input, Label } from "@/components/ui";
import * as api from "@/lib/api";
import { ApiError } from "@/lib/api";

function ProfileContent() {
  const { user, refreshUser, logout } = useAuth();
  const router = useRouter();

  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [saving, setSaving] = useState(false);
  const [deactivating, setDeactivating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  useEffect(() => {
    if (user) {
      setFullName(user.full_name);
      setEmail(user.email);
    }
  }, [user]);

  async function handleSave(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSaving(true);
    setError(null);
    setSuccess(null);

    try {
      await api.updateProfile({ full_name: fullName, email });
      await refreshUser();
      setSuccess("Profile updated.");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to update profile.");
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
      router.push("/");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to deactivate account.");
      setDeactivating(false);
    }
  }

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-slate-900">Profile & Account</h1>
        <p className="mt-1 text-sm text-slate-500">
          Manage your personal details and account status.
        </p>
      </div>

      <Card className="space-y-4">
        <div className="flex items-center justify-between border-b border-slate-100 pb-4">
          <div>
            <p className="text-sm font-medium text-slate-700">Assigned Role</p>
            <p className="text-xs text-slate-500">
              Permissions are enforced server-side.
            </p>
          </div>
          <div className="flex items-center gap-2">
            <Badge>{user?.role ?? "student"}</Badge>
            <Badge tone={user?.approval_status === "approved" ? "success" : "warning"}>
              {user?.approval_status ?? "approved"}
            </Badge>
          </div>
        </div>

        <form onSubmit={handleSave} className="space-y-4">
          <div>
            <Label>Full name</Label>
            <Input
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              required
              minLength={2}
            />
          </div>
          <div>
            <Label>Email</Label>
            <Input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>

          {error && <Alert>{error}</Alert>}
          {success && <Alert tone="success">{success}</Alert>}

          <Button type="submit" disabled={saving}>
            {saving ? "Saving..." : "Save changes"}
          </Button>
        </form>
      </Card>

      <Card className="space-y-3 border-red-200">
        <h2 className="text-base font-semibold text-slate-900">Deactivate account</h2>
        <p className="text-sm text-slate-600">
          Deactivating your account disables sign-in immediately while preserving
          audit integrity.
        </p>
        <Button
          variant="secondary"
          onClick={handleDeactivate}
          disabled={deactivating}
        >
          {deactivating ? "Deactivating..." : "Deactivate my account"}
        </Button>
      </Card>
    </div>
  );
}

export default function ProfilePage() {
  return (
    <RequireAuth>
      <ProfileContent />
    </RequireAuth>
  );
}
