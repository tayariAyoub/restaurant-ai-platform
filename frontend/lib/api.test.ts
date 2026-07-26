import { afterEach, describe, expect, it, vi } from "vitest";

import request, { adminRequest } from "./api";

function jsonResponse(payload: unknown, status = 200) {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: vi.fn().mockResolvedValue(payload),
  } as unknown as Response;
}

describe("api helpers", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("includes browser credentials on requests so HttpOnly auth cookies are sent", async () => {
    const fetchMock = vi.fn().mockResolvedValue(jsonResponse({ ok: true }));
    vi.stubGlobal("fetch", fetchMock);

    await request("/auth/me");

    expect(fetchMock).toHaveBeenCalledWith(
      "/api/auth/me",
      expect.objectContaining({
        credentials: "include",
      }),
    );
  });

  it("omits Authorization when adminRequest has no bearer token", async () => {
    const fetchMock = vi.fn().mockResolvedValue(jsonResponse({ ok: true }));
    vi.stubGlobal("fetch", fetchMock);

    await adminRequest("/auth/me", "");

    const [, options] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(options.credentials).toBe("include");
    expect(options.headers).not.toHaveProperty("Authorization");
  });

  it("keeps bearer Authorization when adminRequest receives a token", async () => {
    const fetchMock = vi.fn().mockResolvedValue(jsonResponse({ ok: true }));
    vi.stubGlobal("fetch", fetchMock);

    await adminRequest("/auth/me", "token-123");

    const [, options] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(options.headers).toMatchObject({
      Authorization: "Bearer token-123",
    });
  });
});
