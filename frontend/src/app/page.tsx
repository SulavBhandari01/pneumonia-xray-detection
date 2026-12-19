import Link from "next/link";

const steps = [
  ["01", "Upload a chest X-ray", "Bring patient details and a chest X-ray into one workspace."],
  ["02", "Review the analysis", "View model predictions alongside the patient’s report."],
  ["03", "Keep care connected", "Download a PDF summary and access previous reports."],
];

export default function Home() {
  return (
    <main className="mx-auto max-w-7xl px-6 py-12 md:px-12 md:py-20">
      <section className="grid items-center gap-12 lg:grid-cols-2 lg:gap-20">
        <div>
          <span className="inline-flex items-center gap-2 rounded-full border border-teal-200 bg-teal-50 px-4 py-2 text-xs font-semibold tracking-wide text-teal-800"><span className="h-2 w-2 rounded-full bg-teal-600" /> A clearer view of patient care</span>
          <h1 className="mt-7 text-5xl font-semibold leading-[1.08] tracking-[-0.055em] text-[#163331] md:text-7xl">From chest X-ray<br />to <span className="text-brand">clearer insight.</span></h1>
          <p className="mt-6 max-w-lg text-lg leading-8 text-slate-600">A focused workspace for chest X-ray analysis, patient records, and reports. Less time managing files. More time for care.</p>
          <div className="mt-8 flex flex-wrap gap-3"><Link href="/login" className="btn btn-primary">Open your workspace <span className="ml-3" aria-hidden="true">↗</span></Link><Link href="/register" className="btn-outline">Create an account</Link></div>
          <p className="mt-5 text-xs leading-6 text-slate-500">For clinical decision support. Predictions require review by a qualified clinician.</p>
        </div>
        <div className="clinical-grid overflow-hidden rounded-[32px] bg-[#123e3a] p-7 text-white shadow-xl md:p-10">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/15 pb-5"><span className="text-sm font-medium">Your care workflow</span><span className="rounded-full bg-white/10 px-3 py-1 text-xs text-teal-100">One connected workspace</span></div>
          <div className="mx-auto my-8 flex h-48 w-48 items-center justify-center rounded-full border border-teal-200/20 bg-teal-100/5">
            <svg viewBox="0 0 120 120" className="h-36 w-36 text-teal-200" fill="none" stroke="currentColor" strokeWidth="2.5" aria-hidden="true"><path d="M55 23v36L42 74M65 23v36l13 15" /><path d="M49 39C37 30 18 53 16 77s9 26 26 18c9-4 12-13 12-25V46M71 39c12-9 31 14 33 38s-9 26-26 18c-9-4-12-13-12-25V46" /><path d="M25 77h17m36 0h17M29 63l14 5m34 0 14-5" opacity=".5" /></svg>
          </div>
          <div className="grid grid-cols-3 gap-3">{["Upload", "Analyze", "Report"].map((label, i) => <div key={label} className="rounded-2xl border border-white/10 bg-white/5 px-3 py-4"><div className="mb-3 text-xs text-teal-200">0{i + 1}</div><div className="text-sm font-medium">{label}</div></div>)}</div>
          <p className="mt-6 text-xs leading-6 text-teal-100/70">Built around doctors, patients, and the information that connects them.</p>
        </div>
      </section>
      <section className="mt-16 border-t border-teal-900/10 pt-9 md:mt-24" aria-labelledby="workflow-title"><div className="mb-7 flex flex-wrap items-center justify-between gap-3"><h2 id="workflow-title" className="text-2xl font-semibold tracking-tight">A simpler path from scan to report</h2><span className="text-sm text-slate-500">Three steps. One workspace.</span></div><div className="grid gap-5 md:grid-cols-3">{steps.map(([number, title, description]) => <article key={number} className="rounded-2xl border border-teal-900/10 bg-white p-6"><span className="text-xs font-semibold text-brand">{number} /</span><h3 className="mt-4 font-semibold text-[#163331]">{title}</h3><p className="mt-2 text-sm leading-6 text-slate-500">{description}</p></article>)}</div></section>
      <footer className="mt-12 flex flex-wrap justify-between gap-3 text-xs text-slate-500"><span>Detection · Chest X-ray workspace</span><span>Patient records. Thoughtfully organized.</span></footer>
    </main>
  );
}
