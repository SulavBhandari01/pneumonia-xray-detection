"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";

function Icon({ name }: { name: 'dashboard' | 'detect' | 'users' | 'reports' | 'logout' }) {
  const common = "h-4 w-4";
  switch (name) {
    case 'dashboard':
      return (
        <svg className={common} viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
          <path d="M3 3h8v8H3V3zm10 0h8v5h-8V3zM3 13h5v8H3v-8zm7 0h11v8H10v-8z" />
        </svg>
      );
    case 'detect':
      return (
        <svg className={common} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
          <circle cx="11" cy="11" r="6" />
          <path d="M20 20l-3.5-3.5" />
        </svg>
      );
    case 'users':
      return (
        <svg className={common} viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
          <path d="M16 11a4 4 0 1 0-8 0 4 4 0 0 0 8 0zm-10 8a6 6 0 1 1 12 0v2H6v-2z" />
        </svg>
      );
    case 'reports':
      return (
        <svg className={common} viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
          <path d="M6 2h9l5 5v15a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2zm9 1v5h5" />
        </svg>
      );
    case 'logout':
      return (
        <svg className={common} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
          <path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4" />
          <path d="M10 17l5-5-5-5" />
          <path d="M15 12H3" />
        </svg>
      );
  }
}

type Role = "DOCTOR" | "PATIENT" | null;

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const [role, setRole] = useState<Role | undefined>(undefined);

  useEffect(() => {
    (async () => {
      try {
        const res = await fetch("/api/accounts/api/me/", { credentials: "include" });
        const data = await res.json().catch(() => ({}));
        if (data && data.authenticated) setRole(data.role as Role);
        else setRole(null);
      } catch {
        setRole(null);
      }
    })();
  }, []);

  const isAdmin = role === null; // superuser/staff returns null
  const isPatient = role === "PATIENT";

  return (
    <div className="min-h-screen bg-[#f4f8f8] text-black">
      <div className="grid grid-cols-12 gap-6 p-6">
        <aside className="col-span-12 md:col-span-3 lg:col-span-2 rounded-2xl border border-teal-900/10 bg-white p-5 shadow-sm md:sticky md:top-6 md:h-[calc(100vh-3rem)]">
          <div className="mb-8 flex items-center gap-2">
            <div className="h-7 w-7 rounded-full bg-brand" />
            <div className="font-semibold">Detection</div>
          </div>
          <nav aria-label="Workspace" className="dashboard-nav space-y-2 text-sm">
            <Link href="/dashboard" aria-current={pathname === "/dashboard" ? "page" : undefined} className="flex items-center gap-2 rounded-lg px-3 py-2 font-medium hover:bg-zinc-50"><Icon name="dashboard" /> Dashboard</Link>
            {(!isPatient) && (
              <Link href="/dashboard/detect" aria-current={pathname.startsWith("/dashboard/detect") ? "page" : undefined} className="flex items-center gap-2 rounded-lg px-3 py-2 font-medium hover:bg-zinc-50"><Icon name="detect" /> Detect</Link>
            )}
            {(isAdmin) && (
              <Link href="/dashboard/users" aria-current={pathname.startsWith("/dashboard/users") ? "page" : undefined} className="flex items-center gap-2 rounded-lg px-3 py-2 font-medium hover:bg-zinc-50"><Icon name="users" /> Users</Link>
            )}
            <Link href="/dashboard/reports" aria-current={pathname.startsWith("/dashboard/reports") ? "page" : undefined} className="flex items-center gap-2 rounded-lg px-3 py-2 font-medium hover:bg-zinc-50"><Icon name="reports" /> Reports</Link>
            <Link href="/logout" className="flex items-center gap-2 rounded-lg px-3 py-2 font-medium hover:bg-zinc-50"><Icon name="logout" /> Logout</Link>
          </nav>
        </aside>
        <main className="col-span-12 md:col-span-9 lg:col-span-10">
          <section className="rounded-2xl border border-teal-900/10 bg-white p-5 md:p-8 shadow-sm min-h-[90vh] flex flex-col">
            {children}
          </section>
        </main>
      </div>
    </div>
  );
}
