# Current CTO Task

## Task ID

`RAI-017`

## Title

Add a production Content Security Policy for the Next.js frontend.

## State

`READY_FOR_ENGINEERING`

## Problem

RestaurantAI has backend security headers, but the public/admin Next.js frontend does not currently set a production Content Security Policy. RAI-010 records this as a remaining production browser-hardening gap before broader public launch.

The policy must improve browser-side protection without breaking the built Next.js app, hiding violations, or pretending that unsafe inline allowances are fully strict when the current static/frontend architecture still needs them.

## Repository Evidence

- `ai-cto/RELEASE_READINESS_AUDIT.md` records `RAI010-MEDIUM-005 - Strict browser Content Security Policy is not implemented`.
- `docs/PRODUCTION_READINESS.md` says no strict CSP is added yet while backend security headers are documented.
- `backend/app/core/security_headers.py` adds API security headers and production HSTS, but does not protect frontend document responses.
- `frontend/next.config.ts` currently configures standalone output and `/api` plus `/uploads` rewrites, but no `headers()` CSP.
- `frontend/package.json` uses Next.js `16.2.9`, React `19.2.7`, ESLint, Vitest, TypeScript, and Playwright.
- `frontend/e2e` already runs against a production standalone Next.js server through `pnpm e2e`.
- Frontend source uses same-origin browser API calls through `/api`, same-origin `/uploads` rewrites, demo Unsplash images, Google Fonts in `WiseAyoTheme.tsx`, data-URI CSS background images, and inline JSON-LD scripts in `RestaurantSite.tsx` and `WiseAyoTheme.tsx`.
- Official Next.js CSP guidance documents nonce-based CSP as the strictest App Router path, but that approach makes pages dynamic and requires request-specific nonce plumbing. The current product needs a narrow production hardening task, not a rendering architecture migration.

## Affected Users

- Public restaurant visitors, because CSP reduces the blast radius of injected scripts, clickjacking, and unexpected resource loading.
- Restaurant owners using the admin dashboard, because admin pages also need browser-side hardening.
- Ayoub and future operators, because production-readiness claims should include a real frontend security header verified by browser smoke tests.

## Business Value

A tested production CSP improves trust before demos move toward public restaurant traffic. It also creates a documented place to review future external script, image, font, storage, analytics, map, or CDN origins instead of silently allowing everything.

## Exact Scope

Allowed:

- Add a production CSP to the Next.js frontend through maintainable configuration.
- Keep the policy compatible with the existing standalone Next.js build, public restaurant pages, admin login/dashboard smoke paths, demo images, same-origin API rewrites, and uploads.
- Add a small reusable CSP builder if it makes the policy testable.
- Add unit tests for CSP construction and source parsing.
- Add or update Playwright smoke coverage proving the header exists and critical pages work without CSP console violations.
- Add minimal documentation/env examples for configurable external image/media/font/connect sources if the repository needs them for real uploads or hosted assets.
- Update CI only if the existing e2e/lint/test/build flow does not exercise the repaired CSP gate.

Not allowed:

- Do not remove or weaken existing frontend validation.
- Do not add `*` wildcard source allowances.
- Do not add production `unsafe-eval`.
- Do not silently allow every inline script/eval.
- Do not use report-only mode as the final gate for this task.
- Do not add blanket ignores, broad source exclusions, or mass suppressions.
- Do not migrate the app to nonce-based dynamic rendering unless repository evidence proves the static/header approach cannot work.
- Do not redesign frontend/admin pages.
- Do not touch backend behavior, auth contracts, tenant isolation, database schema, migrations, pricing, legal text, secrets, production deployment, `main`, or `ai-production-saas-upgrade`.

## Acceptance Criteria

1. Production frontend document responses include a `Content-Security-Policy` header.
2. Development remains usable without requiring Fast Refresh/Turbopack CSP exceptions in normal local development.
3. The production CSP includes at minimum:
   - `default-src 'self'`;
   - `base-uri 'self'`;
   - `object-src 'none'`;
   - `frame-ancestors 'none'`;
   - `form-action 'self'`;
   - `script-src` without `*` and without production `unsafe-eval`;
   - `style-src` without `*`;
   - `connect-src` without `*`;
   - `img-src` supporting current same-origin uploads, data/blob image use, and explicitly configured/known image hosts;
   - `font-src` supporting current font loading;
   - `media-src` supporting current same-origin uploads and explicitly configured/known media hosts.
4. Any use of production `unsafe-inline` is documented and justified by current Next.js/static inline script or style evidence, not hidden.
5. External sources are explicit and configuration-driven where real deployment may need additional trusted hosts.
6. Playwright verifies the CSP header on public and admin frontend pages and fails on CSP browser console violations during covered smoke flows.
7. Existing frontend lint, tests, TypeScript check, production build, and browser smoke pass.
8. Backend tests are not required unless backend or shared operational files change.
9. `git diff --check` and `RUN_STATE.json` JSON validation pass.

## Tests Required

Frontend:

```powershell
cd frontend
pnpm.cmd lint
pnpm.cmd test
pnpm.cmd exec tsc --noEmit
pnpm.cmd build
pnpm.cmd e2e
```

Final checks:

```powershell
git diff --check
python -m json.tool ai-cto/RUN_STATE.json
```

Backend:

```powershell
cd backend
python -m pytest
```

Run backend tests only if backend or shared operational files are changed.

## Risks

- Too strict a policy can break Next.js hydration, inline JSON-LD, Tailwind/style output, Google Fonts, demo images, uploads, or Playwright smoke paths.
- Too loose a policy can create false confidence by allowing all scripts, all connections, or production eval.
- Adding nonce-based CSP now could force dynamic rendering and create broad performance/architecture changes outside the safe task scope.
- S3/CDN origins are operator-specific; this task can add configuration hooks but cannot verify real infrastructure without founder/operator credentials.

## Completion Evidence

Codex must write `ai-cto/IMPLEMENTATION_REPORT.md` with:

- files changed;
- exact CSP directives and external source behavior;
- explanation of any `unsafe-inline` allowance;
- tests added or updated;
- validation commands, versions/counts/warnings, and results;
- confirmation that no backend behavior, auth, tenant isolation, schema, migration, legal text, secret, deployment, or protected branch was changed.
