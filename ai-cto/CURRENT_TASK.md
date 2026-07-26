# Current CTO Task

## Task ID

`RAI-002`

## Title

Support HttpOnly cookie admin sessions in the frontend.

## State

`APPROVED`

Implementation commit: `54fbcaa` - `Support frontend cookie admin sessions`.

CTO decision: `APPROVED`.

## Problem

The backend already supports optional HttpOnly cookie authentication, but the frontend admin login still always stores the bearer token in `localStorage` and the admin shell redirects to login when no bearer token exists. That means the safer cookie-auth mode cannot be used as the primary frontend session path.

For real pilots, `localStorage` bearer tokens are a preventable exposure risk. The platform should be able to run admin sessions using backend-managed HttpOnly cookies while preserving the current bearer-token fallback for local development and compatibility.

## Repository Evidence

- `backend/app/api/auth.py` sets and clears an auth cookie when `settings.auth_cookie_enabled` is true.
- `backend/dependencies.py` accepts the bearer token first and falls back to the configured auth cookie when cookie auth is enabled.
- `backend/tests/test_auth_cookies.py` proves backend cookie login, cookie auth, cookie flags, logout clearing, and bearer-token fallback behavior.
- `frontend/app/admin/login/page.tsx` always stores `response.access_token` in `localStorage` under `restaurant_ai_token`.
- `frontend/lib/auth.ts` only reads/removes `localStorage` and does not know about cookie-auth mode.
- `frontend/lib/api.ts` always adds an `Authorization` header in `adminRequest`, even when cookie auth should be used.
- `frontend/components/admin/AdminShell.tsx` redirects to `/admin/login` if `getToken()` returns an empty string, which blocks cookie-only sessions.
- `.env.example`, `docker-compose.yml`, and `frontend/Dockerfile` do not expose a frontend flag matching backend `AUTH_COOKIE_ENABLED`.
- Backlog item 1 identifies this as the top active hardening issue.

## Affected Users

- Restaurant owners and admins using the admin dashboard in a production or pilot environment.
- Ayoub during demos, because admin auth should look production-aware and not visibly depend on browser-readable bearer tokens.
- Future operators configuring RestaurantAI with safer cookie auth.

## Business Value

This improves production readiness and trust by making the safer existing backend auth path usable from the frontend. It reduces token exposure risk without blocking local development or forcing a backend contract change.

## Exact Scope

Implement frontend support for cookie-auth mode only.

Required behavior:

- Add a frontend public environment flag, `NEXT_PUBLIC_AUTH_COOKIE_ENABLED`.
- When `NEXT_PUBLIC_AUTH_COOKIE_ENABLED=true`:
  - login must not store the returned bearer token in `localStorage`;
  - any stale `restaurant_ai_token` must be removed after login;
  - admin requests must include browser credentials so the HttpOnly cookie is sent;
  - admin requests must omit the `Authorization` header when there is no bearer token;
  - `AdminShell` must not redirect just because no localStorage token exists;
  - logout must clear local token state and call the backend `/auth/logout` endpoint to clear the cookie before returning to `/admin/login`.
- When `NEXT_PUBLIC_AUTH_COOKIE_ENABLED` is not true:
  - existing bearer-token localStorage login behavior must continue to work;
  - existing admin request call sites must continue to work.
- Document the frontend/backend flag pairing in environment examples and production readiness docs.

Likely files:

- `frontend/lib/auth.ts`
- `frontend/lib/api.ts`
- `frontend/app/admin/login/page.tsx`
- `frontend/app/admin/login/page.test.tsx`
- `frontend/components/admin/AdminShell.tsx`
- new or existing frontend tests for `auth`/`api`/`AdminShell`
- `.env.example`
- `docker-compose.yml`
- `frontend/Dockerfile`
- `README.md` and/or `docs/PRODUCTION_READINESS.md`
- `ai-cto/IMPLEMENTATION_REPORT.md`
- `ai-cto/RUN_STATE.json`

## Acceptance Criteria

- Cookie-auth mode is controlled by `NEXT_PUBLIC_AUTH_COOKIE_ENABLED=true`.
- In cookie-auth mode, successful login routes to `/admin` without storing `restaurant_ai_token`.
- In bearer mode, successful login still stores `restaurant_ai_token`.
- In cookie-auth mode, `AdminShell` attempts `/auth/me` and `/admin/restaurants-overview` even when localStorage has no token.
- Without cookie-auth mode and without a token, `AdminShell` still redirects to `/admin/login`.
- `adminRequest` sends `credentials: "include"` and does not emit `Authorization: Bearer ` for an empty token.
- Backend auth behavior remains unchanged.
- No auth weakening, no route changes, no database changes, no admin redesign, no production secrets.

## Tests Required

Frontend tests must cover:

- bearer-mode login stores the access token as today;
- cookie-mode login removes stale local token and does not store the returned access token;
- cookie-mode admin shell calls admin APIs without a local token instead of redirecting immediately;
- bearer-mode admin shell still redirects without a local token;
- `adminRequest` includes credentials and omits authorization when token is empty.

Run:

```powershell
cd frontend
pnpm.cmd test
pnpm.cmd build
```

Because this is auth-adjacent, also run backend tests even if backend files are unchanged:

```powershell
cd backend
python -m pytest
```

## Prohibited Unrelated Changes

- Do not change backend auth routes, token payloads, password rules, roles, or tenant authorization.
- Do not remove bearer-token compatibility.
- Do not change admin page design.
- Do not migrate all admin call sites unless required by tests.
- Do not add OAuth, refresh tokens, MFA, session tables, pricing, billing, deployment, DNS, legal, or customer communication.
- Do not weaken CORS, cookie flags, authorization checks, or tests.

## Risks

- Frontend env flags with `NEXT_PUBLIC_` are build-time values in production builds, so Docker and docs must be clear.
- Some admin pages still call `getToken()` directly; `adminRequest` must tolerate empty token values safely.
- Logout must not leave a cookie session active when cookie auth is enabled.

## Completion Evidence

Codex must provide:

- files changed;
- exact frontend auth behavior by mode;
- tests added/updated;
- validation command results;
- final git status;
- implementation commit hash;
- note that no merge or deployment occurred.
