"use client";
import { displayResultLabel } from "@/app/lib/display-results";
import DisplayGroupingNote from "@/app/components/DisplayGroupingNote";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

type Detail = {
  id: number;
  patient: string | null;
  predicted_label: string;
  probability: number;
  created_at?: string;
  image_url?: string | null;
  pdf_url?: string | null;
};

export default function ReportDetail() {
  const params = useParams<{ id: string }>();
  const base = "/api";
  const [item, setItem] = useState<Detail | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      setError(null);
      const res = await fetch(`${base}/api/reports/${params.id}/`, { credentials: "include" });
      const data = await res.json().catch(() => ({}));
      if (!res.ok || !data.ok) setError((data.error || "Failed to load report") as string);
      else setItem(data.report);
    }
    load();
  }, [params.id]);

  if (error) return <section className="rounded-2xl bg-white p-6 shadow-sm"><p className="text-sm text-red-600">{error}</p></section>;
  if (!item) return <section className="rounded-2xl bg-white p-6 shadow-sm"><p className="text-sm">Loading...</p></section>;

  return (
    <section className="rounded-2xl bg-white p-6 shadow-sm">
      <h2 className="text-xl font-semibold">Report #{item.id}</h2>
      <div className="mt-2 text-sm text-zinc-700">Patient: {item.patient || "—"}</div>
      <div className="mt-1 text-sm">Result: <strong>{displayResultLabel(item.predicted_label)}</strong> · Model confidence: {(item.probability * 100).toFixed(2)}%</div>
      <DisplayGroupingNote />
      {item.image_url && (
        // Medical images are displayed directly without optimization.
        // eslint-disable-next-line @next/next/no-img-element
        <img src={item.image_url} alt="Patient chest X-ray" className="mt-4 w-full max-w-xl rounded" />
      )}
      {item.pdf_url && (
        <div className="mt-4"><a className="btn btn-black" href={`/api/reports/${item.id}/pdf/`} target="_blank" rel="noreferrer">Download PDF</a></div>
      )}
    </section>
  );
}

