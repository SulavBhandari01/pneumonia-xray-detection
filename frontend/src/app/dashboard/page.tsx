"use client";
import { displayedPneumoniaCount } from "@/app/lib/display-results";
import DisplayGroupingNote from "@/app/components/DisplayGroupingNote";
import { useEffect, useState } from "react";

type UserRole = "DOCTOR" | "PATIENT" | null;

export default function DashboardPage() {
  const base = "/api";
  const [me, setMe] = useState<{ username: string; role: UserRole; status: string } | null>(null);
  const [stats, setStats] = useState<{ total_reports: number; pneumonia_count: number; normal_count: number; tuberculosis_count: number; unique_patients: number; last_7_days: {date: string; count: number}[] } | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      const [rMe, rStats] = await Promise.all([
        fetch(`${base}/accounts/api/me/`, { credentials: "include" }),
        fetch(`${base}/api/stats/reports/`, { credentials: "include" }),
      ]);
      const dataMe = await rMe.json().catch(() => ({}));
      if (dataMe && dataMe.authenticated) {
        setMe({ username: dataMe.username, role: dataMe.role as UserRole, status: dataMe.status });
      }
      const dataStats = await rStats.json().catch(() => ({}));
      if (dataStats && dataStats.ok) setStats(dataStats);
      setLoading(false);
    }
    load();
  }, []);

  if (loading) return <div className="text-black">Loading…</div>;

  const isAdmin = !me || me.role === null; // Superuser/staff may have role null

  return (
    <div className="space-y-6 text-black">
      <section>
        <h2 className="text-2xl font-bold">Welcome{me?.username ? `, ${me.username}` : ''}</h2>
        <p className="mt-1 text-sm text-zinc-600">Overview of your latest activity.</p>
        <div className="mt-5 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard label="Status" value={me?.status || '—'} />
          <StatCard label="Role" value={me?.role || (isAdmin ? 'ADMIN' : '—')} />
          <StatCard label="Total reports" value={stats?.total_reports ?? '—'} />
          <StatCard label="Unique patients" value={stats?.unique_patients ?? '—'} />
        </div>
        {stats?.last_7_days && (
          <div className="mt-6 rounded-xl border border-black/10 p-4">
            <div className="text-sm font-semibold">Last 7 days</div>
            <MiniBars values={(stats.last_7_days || []).map(d => d.count)} />
            <div className="mt-3 flex gap-4 text-sm">
              <div>Pneumonia: <strong>{displayedPneumoniaCount(stats)}</strong></div>
              <div>Normal: <strong>{stats.normal_count ?? '—'}</strong></div>
            </div>
            <DisplayGroupingNote />
          </div>
        )}
      </section>
    </div>
  );
}

function StatCard({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="rounded-xl border border-black/10 p-4">
      <div className="text-xs text-muted">{label}</div>
      <div className="mt-2 text-2xl font-semibold">{value}</div>
    </div>
  );
}

function MiniBars({ values }: { values: number[] }) {
  const max = Math.max(1, ...values);
  return (
    <div className="mt-3 flex h-24 items-end gap-1">
      {values.map((v, i) => (
        <div key={i} className="flex-1 rounded bg-brand/60" style={{ height: `${(v / max) * 100}%` }} />
      ))}
    </div>
  );
}

