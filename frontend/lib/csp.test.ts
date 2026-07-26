import { describe, expect, it } from "vitest";

import {
  buildContentSecurityPolicy,
  parseCspSourceList,
  shouldApplyContentSecurityPolicy,
} from "./csp";

describe("content security policy", () => {
  it("builds a production policy with explicit core browser protections", () => {
    const policy = buildContentSecurityPolicy({ NODE_ENV: "production" });

    expect(policy).toContain("default-src 'self'");
    expect(policy).toContain("base-uri 'self'");
    expect(policy).toContain("object-src 'none'");
    expect(policy).toContain("frame-ancestors 'none'");
    expect(policy).toContain("form-action 'self'");
    expect(policy).toContain("script-src 'self' 'unsafe-inline'");
    expect(policy).toContain("style-src 'self' 'unsafe-inline' https://fonts.googleapis.com");
    expect(policy).toContain("img-src 'self' data: blob: https://images.unsplash.com");
    expect(policy).toContain("font-src 'self' data: https://fonts.gstatic.com");
    expect(policy).toContain("connect-src 'self'");
    expect(policy).not.toContain("*");
    expect(policy).not.toContain("'unsafe-eval'");
  });

  it("adds configured external origins without path leakage or duplicates", () => {
    const policy = buildContentSecurityPolicy({
      NODE_ENV: "production",
      CSP_IMAGE_SRC: "https://cdn.example.com/uploads, https://cdn.example.com/gallery",
      CSP_MEDIA_SRC: "https://media.example.com/videos",
      CSP_CONNECT_SRC: "https://api.example.com/v1",
    });

    expect(policy).toContain("img-src 'self' data: blob: https://images.unsplash.com https://cdn.example.com");
    expect(policy).toContain("media-src 'self' data: blob: https://media.example.com");
    expect(policy).toContain("connect-src 'self' https://api.example.com");
    expect(policy.match(/https:\/\/cdn\.example\.com/g)).toHaveLength(1);
  });

  it("rejects wildcard and unsafe eval sources from configuration", () => {
    expect(() => parseCspSourceList("https://*.example.com")).toThrow("wildcards");
    expect(() => parseCspSourceList("*")).toThrow("wildcards");
    expect(() => parseCspSourceList("'unsafe-eval'")).toThrow("unsafe-eval");
    expect(() => parseCspSourceList("http://cdn.example.com")).toThrow("HTTPS");
  });

  it("applies CSP only for production frontend builds", () => {
    expect(shouldApplyContentSecurityPolicy({ NODE_ENV: "production" })).toBe(true);
    expect(shouldApplyContentSecurityPolicy({ NODE_ENV: "development" })).toBe(false);
    expect(shouldApplyContentSecurityPolicy({})).toBe(false);
  });

  it("upgrades insecure requests only when the configured public site URL is HTTPS", () => {
    expect(buildContentSecurityPolicy({ NODE_ENV: "production" })).not.toContain("upgrade-insecure-requests");
    expect(
      buildContentSecurityPolicy({
        NODE_ENV: "production",
        NEXT_PUBLIC_SITE_URL: "http://localhost:3000",
      }),
    ).not.toContain("upgrade-insecure-requests");
    expect(
      buildContentSecurityPolicy({
        NODE_ENV: "production",
        NEXT_PUBLIC_SITE_URL: "https://restaurant.example.com",
      }),
    ).toContain("upgrade-insecure-requests");
  });
});
