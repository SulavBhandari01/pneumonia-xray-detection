"use client";
import { displayResultLabel } from "@/app/lib/display-results";
import DisplayGroupingNote from "@/app/components/DisplayGroupingNote";
import { useEffect, useState, useMemo, useRef } from "react";

type Patient = { id: number; username: string; email: string };

export default function DetectPage() {
  const [file, setFile] = useState<File | null>(null);
  const [patients, setPatients] = useState<Patient[]>([]);
  const [patientId, setPatientId] = useState<number | "">("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<{ id: number; predicted_label: string; probability: number; pdf_url?: string } | null>(null);
  const base = "/api"; // use Next rewrite for same-origin cookies

  const inputRef = useRef<HTMLInputElement | null>(null);
  const previewUrl = useMemo(() => (file ? URL.createObjectURL(file) : null), [file]);
  useEffect(() => () => { if (previewUrl) URL.revokeObjectURL(previewUrl); }, [previewUrl]);

  useEffect(() => {
    async function fetchPatients() {
      try {
        const res = await fetch(`${base}/accounts/api/patients/`, { credentials: "include" });
        if (res.ok) {
          const data = await res.json();
          if (data.ok) setPatients(data.patients || []);
        }
      } catch {
        // ignore
      }
    }
    fetchPatients();
  }, [base]);

  function onChoose(f: File | null) {
    setError(null);
    setResult(null);
    setFile(f);
  }

  function onDrop(e: React.DragEvent<HTMLDivElement>) {
    e.preventDefault();
    const f = e.dataTransfer.files?.[0];
    if (f) onChoose(f);
  }

  async function onUpload(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setResult(null);
    if (!file) { setError("Please choose an image"); return; }
    setLoading(true);
    try {
      const form = new FormData();
      form.append("image", file);
      const selected = patients.find(p => p.id === patientId);
      if (selected) form.append("patient_username", selected.username);
      const url = `${base}/api/upload/`;
      const res = await fetch(url, { method: "POST", credentials: "include", body: form });
      const data = await res.json().catch(() => ({}));
      if (!res.ok || !data.ok) {
        setError((data.error || "Upload failed") as string);
      } else {
        setResult(data);
      }
    } finally { setLoading(false); }
  }

  return (
    <section className="rounded-2xl bg-white p-6 shadow-sm">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold">Pneumonia Detection</h2>
      </div>

      <div className="mt-4 grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Left: uploader */}
        <form className="space-y-4" onSubmit={onUpload}>
          <div
            onDragOver={(e) => e.preventDefault()}
            onDrop={onDrop}
            className="flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-black/15 bg-zinc-50 p-8 text-center hover:bg-zinc-100"
            onClick={(e) => {
              // Open file dialog when clicking the drop zone background only
              if (e.target === e.currentTarget) inputRef.current?.click();
            }}
          >
            <input ref={inputRef} type="file" accept="image/*" className="hidden" onChange={(e) => onChoose(e.target.files?.[0] || null)} />
            <div className="text-sm font-medium">Drag & drop an X‑ray here</div>
            <div className="mt-1 text-xs text-zinc-600">or</div>
            <div className="mt-3">
              <button type="button" className="btn btn-black" onClick={(e) => { e.stopPropagation(); inputRef.current?.click(); }}>
                Choose Image
              </button>
            </div>
            {file && <div className="mt-3 text-xs text-zinc-700">Selected: {file.name}</div>}
          </div>

          <div>
            <label className="label">Assign to patient</label>
            <select className="input" value={patientId} onChange={(e) => setPatientId(e.target.value ? Number(e.target.value) : "") }>
              <option value="">Unassigned (no patient)</option>
              {patients.map(p => (
                <option key={p.id} value={p.id}>{p.username} ({p.email})</option>
              ))}
            </select>
          </div>

          {error && <p className="text-sm text-red-600">{error}</p>}
          <div className="flex gap-3">
            <button className="btn btn-primary" disabled={loading || !file}>{loading ? "Running..." : "Upload & Detect"}</button>
            {file && <button type="button" className="btn btn-black" onClick={() => onChoose(null)}>Clear</button>}
          </div>
        </form>

        {/* Right: preview/result */}
        <div className="rounded-xl border border-black/10 p-4">
          <div className="text-sm font-semibold">Preview</div>
          {previewUrl ? (
            // Local object URLs must remain unoptimized.
            // eslint-disable-next-line @next/next/no-img-element
            <img src={previewUrl} alt="Preview" className="mt-3 max-h-[360px] w-auto rounded" />
          ) : (
            <p className="mt-3 text-xs text-zinc-600">No image selected yet.</p>
          )}

          {result && (
            <div className="mt-4 rounded-lg bg-zinc-50 p-3">
              <div className="text-sm">Prediction: <strong>{displayResultLabel(result.predicted_label)}</strong> · Model confidence: {(result.probability * 100).toFixed(2)}%</div>
              <DisplayGroupingNote />
              {result.pdf_url && (
                <div className="mt-3"><a className="btn btn-black" href={`/api/reports/${result.id}/pdf/`} target="_blank" rel="noreferrer">Download PDF</a></div>
              )}
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
