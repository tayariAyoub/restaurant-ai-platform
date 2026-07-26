import { waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { getToken, hasAdminSessionHint, isCookieAuthEnabled, logout, storeToken, TOKEN_KEY } from "./auth";

describe("auth helpers", () => {
  beforeEach(() => {
    vi.unstubAllEnvs();
    localStorage.clear();
  });

  afterEach(() => {
    vi.unstubAllEnvs();
  });

  it("stores and reads bearer tokens when cookie auth is disabled", () => {
    storeToken("token-123");

    expect(isCookieAuthEnabled()).toBe(false);
    expect(getToken()).toBe("token-123");
    expect(localStorage.getItem(TOKEN_KEY)).toBe("token-123");
    expect(hasAdminSessionHint()).toBe(true);
  });

  it("removes stale bearer tokens when cookie auth is enabled", () => {
    vi.stubEnv("NEXT_PUBLIC_AUTH_COOKIE_ENABLED", "true");
    localStorage.setItem(TOKEN_KEY, "stale-token");

    storeToken("new-token-from-compatible-response");

    expect(isCookieAuthEnabled()).toBe(true);
    expect(getToken()).toBe("");
    expect(localStorage.getItem(TOKEN_KEY)).toBeNull();
    expect(hasAdminSessionHint()).toBe(true);
  });

  it("clears backend cookie sessions during logout when cookie auth is enabled", async () => {
    vi.stubEnv("NEXT_PUBLIC_AUTH_COOKIE_ENABLED", "true");
    localStorage.setItem(TOKEN_KEY, "stale-token");
    const fetchMock = vi.fn().mockResolvedValue(new Response(null, { status: 204 }));
    const redirect = vi.fn();

    logout({ fetcher: fetchMock, redirect });

    expect(localStorage.getItem(TOKEN_KEY)).toBeNull();
    expect(fetchMock).toHaveBeenCalledWith("/api/auth/logout", {
      method: "POST",
      credentials: "include",
    });
    await waitFor(() => expect(redirect).toHaveBeenCalled());
  });
});
