"use client";
import Link from "next/link";
import { useState } from "react";
import { useRouter } from "next/navigation";

export default function LoginPage() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  // Use Next.js rewrite to keep requests same-origin: /api/**
  const base = "/api";

  async function fetchCsrf() {
    const res = await fetch(`${base}/accounts/api/csrf/`, { credentials: "include" });
    if (!res.ok) return null;
    const data = await res.json().catch(() => ({}));
    return data.csrfToken as string | null;
  }

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const csrf = await fetchCsrf();
      const res = await fetch(`${base}/accounts/api/login/`, {
        method: "POST",
        credentials: "include",
        headers: {
          "Content-Type": "application/json",
          ...(csrf ? { "X-CSRFToken": csrf } : {}),
        },
        body: JSON.stringify({ username, password }),
      });
      if (res.ok) {
        router.push("/dashboard");
      } else {
        const data = await res.json().catch(() => ({}));
        setError(data.error || "Login failed");
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="grid min-h-screen grid-cols-1 md:grid-cols-2 bg-white">
      {/* Left column */}
      <div className="px-8 md:px-16 py-10 flex flex-col text-black">
        <div className="mb-12">
          <div className="flex items-center gap-2">
            <div className="h-7 w-7 rounded-full bg-brand" />
            <span className="text-lg font-semibold">Detection</span>
          </div>
        </div>

        <div className="auth-shell">
          <h1 className="auth-title">Sign in</h1>
          <form className="space-y-4" onSubmit={onSubmit}>
            <div>
              <label className="label">Username</label>
              <input className="input" value={username} onChange={(e) => setUsername(e.target.value)} required />
            </div>
            <div>
              <label className="label">Password</label>
              <input className="input" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
            </div>
            {error && <p className="text-sm text-red-600">{error}</p>}
            <div className="flex items-center justify-between">
              <button className="btn btn-primary w-40" disabled={loading}>
                {loading ? "Logging in..." : "Login"}
              </button>
              <a href="/api/accounts/password-reset/" className="text-xs text-brand">Forgot your password?</a>
            </div>
          </form>

          <div className="mt-6">
            <Link href="/register" className="btn btn-black w-full">Create new account</Link>
          </div>

          <footer className="mt-16 text-center text-xs text-black">
            <a href="#">Terms and conditions</a>
            <span className="mx-3">•</span>
            <a href="#">Privacy policy</a>
          </footer>
        </div>
      </div>

      {/* Right column hero */}
      <div className="hidden md:block relative bg-teal-50">
        <div className="absolute inset-0 border-l border-black/5" />
        <div className="flex h-full items-center justify-center">
          <div className="max-w-md px-8">
            <h2 className="text-4xl md:text-5xl font-extrabold leading-tight tracking-tight">
              Better insight.<br />Connected care.
            </h2>
            <div className="mt-6 h-2 w-24 rounded-full bg-brand" />
            <p className="mt-4 text-xs text-muted">Analyze chest X-rays and keep patient reports in one workspace.</p>
          </div>
        </div>
      </div>
    </div>
  );
}
