"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth-context";
import type { UserRole } from "@/lib/api";
import { Alert, ButtonLink, Card } from "@/components/ui";

export default function RequireAuth({
  children,
  allowedRoles,
}: {
  children: React.ReactNode;
  allowedRoles?: UserRole[];
}) {
  const { user, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading && !user) {
      router.replace("/login");
    }
  }, [loading, user, router]);

  if (loading || !user) {
    return (
      <div className="flex min-h-[50vh] items-center justify-center text-slate-500">
        Loading...
      </div>
    );
  }

  if (allowedRoles && !allowedRoles.includes(user.role)) {
    return (
      <Card className="mx-auto max-w-lg space-y-4">
        <Alert tone="danger">
          Access denied. Your account role ({user.role}) does not have permission
          to view this portal.
        </Alert>
        <ButtonLink href="/dashboard" variant="secondary">
          Go to Dashboard →
        </ButtonLink>
      </Card>
    );
  }

  return <>{children}</>;
}
