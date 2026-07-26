export const TOKEN_KEY = "restaurant_ai_token";

type LogoutOptions = {
  fetcher?: typeof fetch;
  redirect?: () => void;
};

export function isCookieAuthEnabled() {
  return process.env.NEXT_PUBLIC_AUTH_COOKIE_ENABLED === "true";
}

export function getToken() {
  if (typeof window === "undefined") return "";
  if (isCookieAuthEnabled()) return "";
  return localStorage.getItem(TOKEN_KEY) || "";
}

export function storeToken(token: string) {
  if (typeof window === "undefined") return;
  if (isCookieAuthEnabled()) {
    localStorage.removeItem(TOKEN_KEY);
    return;
  }
  localStorage.setItem(TOKEN_KEY, token);
}

export function hasAdminSessionHint() {
  return isCookieAuthEnabled() || getToken() !== "";
}

export function logout(options: LogoutOptions = {}) {
  if (typeof window === "undefined") return;

  localStorage.removeItem(TOKEN_KEY);
  const redirect = options.redirect || (() => {
    window.location.href = "/admin/login";
  });

  if (!isCookieAuthEnabled()) {
    redirect();
    return;
  }

  void (options.fetcher || fetch)("/api/auth/logout", {
    method: "POST",
    credentials: "include",
  })
    .catch(() => undefined)
    .finally(redirect);
}
