import type { NextConfig } from "next";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";

const nextConfig: NextConfig = {
  skipTrailingSlashRedirect: true,
  async rewrites() {
    // Proxy backend under /api to keep cookies same-origin during development
    return [
      {
        source: "/api/:path*",
        destination: `${API_BASE}/:path*/`,
      },
    ];
  },
};

export default nextConfig;
