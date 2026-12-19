"use client";
import Link from "next/link";
import { useState } from "react";
import { useRouter } from "next/navigation";

export default function RegisterPage() {
  // Match Django registration form fields
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password1, setPassword1] = useState("");
  const [password2, setPassword2] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const router = useRouter();
  const base = "/api"; // proxy to Django via Next rewrite

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    if (password1 !== password2) {
      setError("Passwords do not match");
      return;
    }
    setLoading(true);
    try {
      const res = await fetch(`${base}/accounts/api/register/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify({ username, email, password1, password2 }),
      });
      const data = await res.json().catch(() => ({}));
      if (res.ok && data.ok) {
        router.push("/login");
      } else {
        const errs = data.errors as Record<string, string[]> | undefined;
        const first = errs ? Object.values(errs).flat().join("; ") : data.message || "Registration failed";
        setError(first);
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
          <h1 className="auth-title">Create your account</h1>
          <form className="space-y-4" onSubmit={onSubmit}>
            <input className="input" placeholder="Username" value={username} onChange={(e) => setUsername(e.target.value)} required />
            <input className="input" placeholder="Email address" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
            <input className="input" placeholder="Password" type="password" value={password1} onChange={(e) => setPassword1(e.target.value)} required />
            <input className="input" placeholder="Confirm password" type="password" value={password2} onChange={(e) => setPassword2(e.target.value)} required />
            {error && <p className="text-sm text-red-600">{error}</p>}
            <button className="btn btn-primary w-full" disabled={loading}>
              {loading ? "Signing up..." : "Sign Up"}
            </button>
            <p className="text-xs text-black">After registering, an admin will approve your account and assign your role.</p>
          </form>

          <div className="mt-3">
            <Link href="/login" className="btn btn-black w-full">Back to login</Link>
          </div>

          <footer className="mt-16 text-center text-xs text-black">
            <a href="#">Terms and conditions</a>
            <span className="mx-3">•</span>
            <a href="#">Privacy policy</a>
          </footer>
        </div>
      </div>

      {/* Right solid blue panel */}
      <div className="hidden md:block relative">
        <div className="absolute inset-0 bg-brand" />
        <div className="absolute bottom-8 right-10 text-white font-semibold">Detection</div>
      </div>
    </div>
  );
}
