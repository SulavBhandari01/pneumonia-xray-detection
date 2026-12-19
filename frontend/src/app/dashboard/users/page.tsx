"use client";
import React, { useEffect, useRef, useState } from "react";

type User = { id: number; username: string; email: string; role: string | null; status: string };

export default function UsersPage() {
  const base = "/api"; // use Next rewrite
  const [users, setUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(10);

  async function load() {
    try {
      const res = await fetch(`${base}/accounts/api/users/`, { credentials: "include" });
      const data = await res.json().catch(() => ({}));
      if (!res.ok || !data.ok) setError((data.error || "Failed to load users") as string);
      else setUsers(data.users);
    } finally { setLoading(false); }
  }

  useEffect(() => { load(); }, []);

  async function updateUser(u: User, payload: Partial<Pick<User, 'role' | 'status'>>) {
    setError(null);
    const res = await fetch(`${base}/accounts/api/users/${u.id}/update/`, {
      method: "POST",
      credentials: "include",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok || !data.ok) setError((data.error || "Update failed") as string);
    await load();
  }

  const totalPages = Math.max(1, Math.ceil(users.length / pageSize));
  const start = (page - 1) * pageSize;
  const slice = users.slice(start, start + pageSize);

  return (
    <section className="rounded-2xl bg-white p-6 shadow-sm min-h-[90vh] flex flex-col">
      <div className="flex items-center justify-between gap-3">
        <h2 className="text-xl font-semibold">Users</h2>
        <div className="flex items-center gap-2">
          <label className="text-sm text-zinc-600">Rows:</label>
          <select className="input w-24" value={pageSize} onChange={(e) => { setPage(1); setPageSize(Number(e.target.value)); }}>
            <option value={10}>10</option>
            <option value={25}>25</option>
            <option value={50}>50</option>
          </select>
          <button className="btn btn-black" onClick={() => { setLoading(true); setError(null); void load(); }}>Refresh</button>
        </div>
      </div>
      {error && <p className="mt-3 text-sm text-red-600">{error}</p>}
      {loading ? (
        <p className="mt-4 text-sm">Loading...</p>
      ) : (
        <>
        <div className="mt-4 overflow-auto flex-1">
          <table className="w-full text-sm">
            <thead className="sticky top-0 bg-white">
              <tr className="text-left">
                <th className="py-2">Username</th>
                <th className="py-2">Email</th>
                <th className="py-2">Role</th>
                <th className="py-2">Status</th>
                <th className="py-2">Actions</th>
              </tr>
            </thead>
            <tbody>
              {slice.map((u) => (
                <tr key={u.id} className="border-t">
                  <td className="py-2">{u.username}</td>
                  <td className="py-2">{u.email}</td>
                  <td className="py-2">{u.role || "—"}</td>
                  <td className="py-2">{u.status}</td>
                  <td className="py-2">
                    {u.status === 'PENDING' ? (
                      <ActionDropdown onAction={(type) => {
                        if (type === 'REJECT') return updateUser(u, { status: 'REJECTED' });
                        if (type === 'DOCTOR') return updateUser(u, { status: 'APPROVED', role: 'DOCTOR' });
                        return updateUser(u, { status: 'APPROVED', role: 'PATIENT' });
                      }} />
                    ) : (
                      <span className="text-xs text-zinc-600">No actions available</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="mt-4 flex items-center justify-between text-sm">
          <div>
            Showing {users.length === 0 ? 0 : start + 1}–{Math.min(users.length, start + slice.length)} of {users.length}
          </div>
          <div className="flex items-center gap-2">
            <button className="btn btn-outline" disabled={page <= 1} onClick={() => setPage(p => Math.max(1, p - 1))}>Prev</button>
            <span>Page {page} / {totalPages}</span>
            <button className="btn btn-outline" disabled={page >= totalPages} onClick={() => setPage(p => Math.min(totalPages, p + 1))}>Next</button>
          </div>
        </div>
        </>
      )}
    </section>
  );
}

function ActionDropdown({ onAction }: { onAction: (type: 'PATIENT' | 'DOCTOR' | 'REJECT') => void }) {
  const [open, setOpen] = useState(false);
  const [dropUp, setDropUp] = useState(false);
  const btnRef = useRef<HTMLButtonElement | null>(null);

  useEffect(() => {
    if (!open) return;
    const calc = () => {
      const r = btnRef.current?.getBoundingClientRect();
      if (!r) return;
      const spaceBelow = window.innerHeight - r.bottom;
      setDropUp(spaceBelow < 180); // open upwards if not enough space
    };
    calc();
    const onDoc = (e: MouseEvent) => {
      const t = e.target as Node;
      if (btnRef.current && !btnRef.current.parentElement?.contains(t)) setOpen(false);
    };
    window.addEventListener('resize', calc);
    window.addEventListener('scroll', calc, true);
    document.addEventListener('click', onDoc);
    return () => {
      window.removeEventListener('resize', calc);
      window.removeEventListener('scroll', calc, true);
      document.removeEventListener('click', onDoc);
    };
  }, [open]);

  return (
    <div className="relative inline-block text-left">
      <button ref={btnRef} className="btn btn-outline" onClick={(e) => { e.stopPropagation(); setOpen(o => !o); }}>
        Choose action
      </button>
      {open && (
        <div className={`absolute z-20 w-56 rounded-md border border-black/10 bg-white shadow-lg ${dropUp ? 'bottom-full mb-2 right-0' : 'top-full mt-2 right-0'}`}>
          <button className="block w-full px-4 py-2 text-left text-sm hover:bg-zinc-50" onClick={() => { setOpen(false); onAction('PATIENT'); }}>Approve as Patient</button>
          <button className="block w-full px-4 py-2 text-left text-sm hover:bg-zinc-50" onClick={() => { setOpen(false); onAction('DOCTOR'); }}>Approve as Doctor</button>
          <div className="my-1 h-px bg-black/10" />
          <button className="block w-full px-4 py-2 text-left text-sm text-red-700 hover:bg-red-50" onClick={() => { setOpen(false); onAction('REJECT'); }}>Reject</button>
        </div>
      )}
    </div>
  );
}
