"use client";

import { useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth-context";
import { Badge, Button } from "@/components/ui";
import type { UserRole } from "@/lib/api";

type NavItem = {
  href: string;
  label: string;
  roles?: UserRole[];
};

const links: NavItem[] = [
  { href: "/student/dashboard", label: "Student Portal", roles: ["student"] },
  { href: "/company/dashboard", label: "Company Portal", roles: ["company"] },
  { href: "/college/dashboard", label: "College Portal", roles: ["college"] },
  { href: "/admin/dashboard", label: "Admin Portal", roles: ["admin"] },
  { href: "/resumes", label: "Resumes", roles: ["student", "admin"] },
  { href: "/jobs", label: "Jobs" },
  { href: "/market", label: "Market scan", roles: ["student", "admin"] },
  { href: "/cv-builder", label: "CV builder", roles: ["student", "admin"] },
  { href: "/profile", label: "Profile" },
];

export default function Navbar() {
  const { user, logout, loading } = useAuth();
  const pathname = usePathname();
  const router = useRouter();
  const [mobileOpen, setMobileOpen] = useState(false);

  const visibleLinks = user
    ? links.filter((link) => !link.roles || link.roles.includes(user.role))
    : [];

  return (
    <header className="border-b border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
        <Link
          href="/"
          className="text-lg font-semibold text-slate-900 dark:text-slate-100"
          onClick={() => setMobileOpen(false)}
        >
          SkillBridge AI
        </Link>

        {!loading && user && (
          <nav className="hidden gap-5 md:flex">
            {visibleLinks.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                className={`text-sm font-medium ${
                  pathname?.startsWith(link.href)
                    ? "text-brand-600 dark:text-brand-400"
                    : "text-slate-600 hover:text-slate-900 dark:text-slate-300 dark:hover:text-white"
                }`}
              >
                {link.label}
              </Link>
            ))}
          </nav>
        )}

        <div className="flex items-center gap-3">
          {!loading && user ? (
            <>
              <div className="hidden items-center gap-2 sm:flex">
                <span className="text-sm text-slate-600 dark:text-slate-300">
                  {user.full_name}
                </span>
                <Badge>{user.role}</Badge>
              </div>
              <Button
                variant="secondary"
                className="hidden sm:inline-flex"
                onClick={() => {
                  logout();
                  router.push("/");
                }}
              >
                Sign out
              </Button>
              <button
                type="button"
                className="inline-flex items-center justify-center rounded-lg border border-slate-300 px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50 md:hidden dark:border-slate-700 dark:text-slate-200"
                aria-label="Toggle navigation menu"
                aria-expanded={mobileOpen}
                onClick={() => setMobileOpen((open) => !open)}
              >
                {mobileOpen ? "Close" : "Menu"}
              </button>
            </>
          ) : (
            !loading && (
              <>
                <Link href="/login">
                  <Button variant="ghost">Sign in</Button>
                </Link>
                <Link href="/register">
                  <Button>Get started</Button>
                </Link>
              </>
            )
          )}
        </div>
      </div>

      {!loading && user && mobileOpen && (
        <div className="border-t border-slate-200 bg-white px-6 py-4 md:hidden dark:border-slate-800 dark:bg-slate-900">
          <div className="mb-3 flex items-center justify-between border-b border-slate-100 pb-3 dark:border-slate-800">
            <span className="text-sm font-medium text-slate-800 dark:text-slate-200">
              {user.full_name}
            </span>
            <Badge>{user.role}</Badge>
          </div>
          <nav className="flex flex-col space-y-2">
            {visibleLinks.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                onClick={() => setMobileOpen(false)}
                className={`rounded-lg px-3 py-2 text-sm font-medium ${
                  pathname?.startsWith(link.href)
                    ? "bg-brand-50 text-brand-600 dark:bg-slate-800 dark:text-brand-400"
                    : "text-slate-600 hover:bg-slate-50 hover:text-slate-900 dark:text-slate-300 dark:hover:bg-slate-800"
                }`}
              >
                {link.label}
              </Link>
            ))}
            <Button
              variant="secondary"
              className="mt-2 w-full"
              onClick={() => {
                setMobileOpen(false);
                logout();
                router.push("/");
              }}
            >
              Sign out
            </Button>
          </nav>
        </div>
      )}
    </header>
  );
}
