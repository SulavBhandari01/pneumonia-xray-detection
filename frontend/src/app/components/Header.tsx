"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";

export default function Header() {
  const pathname = usePathname();
  const hide = pathname?.startsWith("/dashboard");
  if (hide) return null;
  return (
    <header className="sticky top-0 z-10 border-b border-black/10 bg-white/80 backdrop-blur">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-3 text-black">
        <Link href="/" className="flex items-center gap-2">
          <span className="inline-block h-9 w-9 rounded-xl bg-brand shadow-sm" />
          <span className="font-semibold">Detection</span>
        </Link>
        <nav className="flex items-center gap-3">
          <Link href="/login" className="text-sm font-medium text-slate-600">Sign in</Link><Link href="/register" className="btn btn-primary">Get started</Link>
        </nav>
      </div>
    </header>
  );
}
