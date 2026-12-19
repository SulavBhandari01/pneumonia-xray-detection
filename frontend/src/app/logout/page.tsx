"use client";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

export default function LogoutPage() {
  const router = useRouter();
  const [done, setDone] = useState(false);

  useEffect(() => {
    (async () => {
      try {
        await fetch("/api/accounts/api/logout/", { method: "POST", credentials: "include" });
      } catch {
        // ignore
      }
      setDone(true);
      router.replace("/login");
    })();
  }, [router]);

  return (
    <div className="min-h-screen flex items-center justify-center bg-white text-black">
      <div className="rounded-xl border border-black/10 p-6 text-center">
        <div className="text-lg font-semibold">{done ? "Logged out" : "Logging out..."}</div>
        <p className="mt-2 text-sm text-zinc-600">Redirecting to login</p>
      </div>
    </div>
  );
}

