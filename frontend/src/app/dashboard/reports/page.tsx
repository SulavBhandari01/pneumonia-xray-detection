"use client";
import { displayResultLabel } from "@/app/lib/display-results";
import DisplayGroupingNote from "@/app/components/DisplayGroupingNote";
import Link from "next/link";
import { useEffect, useState } from "react";

type Report = {
  id: number;
  patient: string | null;
  predicted_label: string;
  probability: number;
  created_at: string;
  image_url?: string | null;
  pdf_url?: string | null;
};

export default function ReportsPage() {
  const base = "/api";
  const [items, setItems] = useState<Report[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    try {
      const res = await fetch(`${base}/api/reports/`, { credentials: "include" });
      const data = await res.json().catch(() => ({}));
      if (!res.ok || !data.ok) setError((data.error || "Failed to load reports") as string);
      else setItems(data.reports || []);
    } finally { setLoading(false); }
  }

  useEffect(() => { load(); }, []);

  return (
    <section className="rounded-2xl bg-white p-6 shadow-sm">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-semibold">Reports</h2>
        <button className="btn btn-black" onClick={() => { setLoading(true); setError(null); void load(); }}>Refresh</button>
      </div>
      <DisplayGroupingNote />
      {error && <p className="mt-3 text-sm text-red-600">{error}</p>}
      {loading ? (
        <p className="mt-4 text-sm">Loading...</p>
      ) : (
        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left">
                <th className="py-2">ID</th>
                <th className="py-2">Patient</th>
                <th className="py-2">Label</th>
                <th className="py-2">Model confidence</th>
                <th className="py-2">Date</th>
                <th className="py-2">Actions</th>
              </tr>
            </thead>
            <tbody>
              {items.map(r => (
                <tr key={r.id} className="border-t">
                  <td className="py-2">{r.id}</td>
                  <td className="py-2">{r.patient || "—"}</td>
                  <td className="py-2">{displayResultLabel(r.predicted_label)}</td>
                  <td className="py-2">{(r.probability * 100).toFixed(2)}%</td>
                  <td className="py-2">{new Date(r.created_at).toLocaleString()}</td>
                  <td className="py-2 space-x-2">
                    <Link className="btn btn-primary" href={`/dashboard/reports/${r.id}`}>View</Link>
                    {r.pdf_url && (
                      <a className="btn btn-black" href={`/api/reports/${r.id}/pdf/`} target="_blank" rel="noreferrer">PDF</a>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}

