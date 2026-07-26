import type { NextConfig } from "next";
import { buildContentSecurityPolicy, shouldApplyContentSecurityPolicy } from "./lib/csp";

const configuredBackendUrl = process.env.BACKEND_INTERNAL_URL?.trim();
const fallbackBackendUrl = process.env.VERCEL ? "" : "http://localhost:8000";
const backendProxyUrl = (configuredBackendUrl || fallbackBackendUrl).replace(/\/$/, "");
const contentSecurityPolicy = shouldApplyContentSecurityPolicy()
  ? buildContentSecurityPolicy()
  : "";

const nextConfig: NextConfig = {
  output: "standalone",
  async headers() {
    if (!contentSecurityPolicy) {
      return [];
    }

    return [
      {
        source: "/:path*",
        headers: [
          {
            key: "Content-Security-Policy",
            value: contentSecurityPolicy,
          },
        ],
      },
    ];
  },
  async rewrites() {
    if (!backendProxyUrl) {
      return [];
    }

    return [
      {
        source: "/api/:path*",
        destination: `${backendProxyUrl}/api/:path*`,
      },
      {
        source: "/uploads/:path*",
        destination: `${backendProxyUrl}/uploads/:path*`,
      },
    ];
  },
};

export default nextConfig;
