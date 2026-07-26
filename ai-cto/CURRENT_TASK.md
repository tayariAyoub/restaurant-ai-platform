# Current CTO Task

## Task ID

`RAI-008`

## Title

Add CSRF origin protection for cookie-auth admin mutations.

## State

`APPROVED`

Implementation commit: `83ea294` - `Add cookie admin CSRF protection`.

CTO decision: `APPROVED`.

## Problem

RestaurantAI now supports HttpOnly cookie admin sessions. Cookie sessions reduce JavaScript token exposure, but browser cookies are automatically attached to requests. The backend currently relies on CORS and SameSite cookie settings, yet there is no explicit CSRF/origin check for state-changing admin requests.

For production-style cookie auth, admin mutations should reject cross-site requests before they reach tenant-sensitive owner workflows.

## Repository Evidence

- `backend/app/dependencies.py` reads the bearer token first, then falls back to `settings.auth_cookie_name` when `AUTH_COOKIE_ENABLED=true`.
- `backend/app/main.py` enables `CORSMiddleware` with `allow_credentials=True` and origins from `cors_origins(settings)`.
- `backend/app/core/config.py` validates `FRONTEND_ORIGIN`/`FRONTEND_URL`, `AUTH_COOKIE_ENABLED`, `AUTH_COOKIE_SECURE`, and `AUTH_COOKIE_SAMESITE`, but has no CSRF-specific setting or origin enforcement.
- `frontend/lib/api.ts` sends `credentials: "include"` for requests, including `adminRequest`.
- Admin mutation routes live under the backend admin router prefix `/admin`, mounted under `settings.api_prefix` in `backend/app/main.py`.
- Existing tests cover cookie auth behavior in `backend/tests/test_auth_cookies.py` and security headers/rate limits in `backend/tests/test_security_hardening.py`.
- No repository evidence shows CSRF tokens, Origin/Referer enforcement, or admin mutation CSRF tests.

## Affected Users

- Restaurant owners using cookie-backed admin sessions.
- Super admins managing restaurants, users, menus, media, AI knowledge, orders, and reservations.
- Ayoub during first pilots, because authentication hardening must be credible before real restaurant data is managed.

## Business Value

This closes a concrete security gap introduced by enabling browser cookie sessions. It makes cookie auth safer without changing owner workflows, public customer flows, tenant data models, or visual UI.

## Exact Scope

Implement a small backend CSRF protection slice:

- Add middleware/helper logic that applies only when `AUTH_COOKIE_ENABLED=true`.
- Protect unsafe HTTP methods: `POST`, `PUT`, `PATCH`, and `DELETE`.
- Apply protection only to admin API paths mounted under `settings.api_prefix` plus `/admin`.
- Enforce only when the configured auth cookie is present and the request is not using bearer `Authorization`.
- Accept requests whose `Origin` matches the configured frontend origin.
- Accept requests with a matching `Referer` origin when `Origin` is absent.
- Reject missing, `null`, malformed, or untrusted origins/referers with a clear `403`.
- Leave safe methods such as `GET`, `HEAD`, and `OPTIONS` untouched.
- Leave public/customer routes and bearer-token API clients untouched.
- Add focused backend tests for allowed and rejected cases.
- Optionally add a small production config warning/error only if repository evidence shows wildcard origins would undermine the CSRF check.

Likely files:

- `backend/app/core/csrf.py`
- `backend/app/main.py`
- `backend/tests/test_security_hardening.py` or a focused new backend test file
- maybe `backend/app/core/config.py`
- `ai-cto/IMPLEMENTATION_REPORT.md`
- `ai-cto/RUN_STATE.json`

## Acceptance Criteria

- Cookie-auth admin `POST`/`PUT`/`PATCH`/`DELETE` requests without a trusted `Origin` or fallback `Referer` are rejected with `403`.
- Cookie-auth admin unsafe requests with trusted frontend `Origin` are allowed.
- Cookie-auth admin unsafe requests with trusted frontend `Referer` and no `Origin` are allowed.
- Admin `GET`/`HEAD`/`OPTIONS` requests are not blocked by CSRF middleware.
- Requests without the auth cookie, including bearer-token requests, are not newly blocked by this CSRF middleware.
- Public/customer routes are not blocked by this CSRF middleware.
- CORS behavior remains unchanged except for the added CSRF check on cookie-auth admin mutations.
- No frontend UI redesign, auth contract break, tenant isolation weakening, database schema/migration, pricing, legal, domain/DNS, deployment, customer communication, or production secret changes.

## Tests Required

Run focused backend security/auth tests:

```powershell
cd backend
python -m pytest tests/test_security_hardening.py tests/test_auth_cookies.py
```

Run full backend tests:

```powershell
cd backend
python -m pytest
```

Frontend validation is optional unless frontend files change. If frontend files change, run:

```powershell
cd frontend
pnpm.cmd test
pnpm.cmd build
```

Run whitespace/JSON checks:

```powershell
git diff --check
python -m json.tool ai-cto/RUN_STATE.json
```

## Prohibited Unrelated Changes

- Do not implement a full CSRF token system unless the origin-check approach proves inadequate for this scoped task.
- Do not change login/logout response payloads or bearer-token compatibility.
- Do not touch public order/reservation/chat behavior.
- Do not redesign frontend/admin UI.
- Do not change database schema or migrations.
- Do not weaken authentication, authorization, tenant isolation, security headers, rate limits, production config blockers, or tests.
- Do not merge into `main` or `ai-production-saas-upgrade`.
- Do not deploy, force-push, change pricing, legal documents, domains, DNS, production secrets, or contact customers.

## Risks

- Proxies may affect `Origin`/`Referer` forwarding; tests should document the expected frontend-origin behavior.
- Same-origin Next.js rewrites must preserve a trusted origin for cookie-auth admin mutations.
- Over-broad middleware could block public customer forms or bearer-token API clients, so path/method/cookie checks must be narrow.
- Under-broad middleware could leave admin mutations exposed, so tests must include blocked missing and untrusted origins.

## Completion Evidence

Codex must provide:

- files changed;
- exact CSRF/origin rules added;
- tests added/updated;
- focused backend test results;
- full backend test results;
- frontend test/build results if frontend files changed;
- whitespace and JSON validation results;
- implementation commit hash;
- CTO review decision;
- confirmation that the approved task branch was pushed and integrated into `autonomous-integration`;
- confirmation that no merge to `main` or `ai-production-saas-upgrade`, deployment, force-push, destructive operation, or founder-only action occurred.
