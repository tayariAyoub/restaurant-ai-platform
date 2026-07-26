# CTO Review

Task: RAI-017 - Add a production Content Security Policy for the Next.js frontend

Branch: `autonomous/rai-017-production-csp`

Implementation commits reviewed:

- `15144a1` - Add production frontend CSP
- `c497161` - Tighten CSP source validation
- `2c193cb` - Clarify CSP source environment guidance

Review date: 2026-07-26

Decision: `APPROVED`

Product readiness verdict after this task: `NOT_READY_FOR_PILOT`

## Review Evidence

- Inspected the complete diff from the RAI-017 plan commit `5c84b62` through `2c193cb`.
- Confirmed the change is limited to frontend CSP configuration, CSP tests, Playwright CSP smoke coverage, frontend test-runner reliability, Docker/env wiring, documentation, and CTO evidence files.
- Confirmed no backend application behavior, authentication, authorization, tenant-isolation logic, database schema, Alembic migration, production secret, legal fact, pricing, deployment, protected branch merge, force-push, or customer communication was changed.

## CSP Review

Approved:

- `frontend/next.config.ts` adds `Content-Security-Policy` through Next.js `headers()` only when `NODE_ENV` is production.
- Development mode remains free of the production CSP so local Fast Refresh/Turbopack workflows are not forced through production exceptions.
- `frontend/lib/csp.ts` builds a readable directive set with:
  - `default-src 'self'`;
  - `base-uri 'self'`;
  - `object-src 'none'`;
  - `frame-ancestors 'none'`;
  - `frame-src 'none'`;
  - `form-action 'self'`;
  - same-origin `connect-src`;
  - explicit current image/font/style origins.
- No wildcard source is introduced.
- Production `unsafe-eval` is not allowed.
- Configured extra source variables are normalized to explicit HTTPS origins and reject wildcards, HTTP origins, invalid origins, `unsafe-eval`, and configured inline allowances.
- `upgrade-insecure-requests` is conditional on an HTTPS `NEXT_PUBLIC_SITE_URL`, which avoids breaking local production smoke tests over HTTP.

## Inline Allowance Review

Approved with documented debt:

- `script-src 'unsafe-inline'` and `style-src 'unsafe-inline'` are present.
- This is not ideal CSP, but it is honest and compatible with the current app because the repository uses Next.js static/standalone output, inline JSON-LD scripts, React style attributes, and theme-level `<style>` content.
- The implementation documents this as debt instead of presenting it as a fully strict nonce-based policy.
- A nonce-based CSP remains a later architecture task if the product needs stronger XSS mitigation after current production blockers are closed.

## Test Review

Approved:

- `frontend/lib/csp.test.ts` covers directive construction, source normalization/deduplication, wildcard rejection, HTTP rejection, `unsafe-eval` rejection, production-only behavior, and conditional HTTPS upgrade behavior.
- `frontend/e2e/security-csp.spec.ts` verifies real production standalone responses include CSP on public and admin pages.
- Playwright verifies Bella Napoli public navigation, Wise & Ayo font/image compatibility, and admin login/dashboard smoke behavior without CSP console violations.
- `frontend/vitest.config.ts` raises per-test timeout to `15_000` ms. This is accepted because the full suite exposed existing heavy UI tests timing out under parallel load, the same tests passed individually, no assertions were removed, and the final suite passes.

## Validation Reviewed

- `pnpm.cmd exec vitest run lib/csp.test.ts`: passed, `1` file, `5` tests.
- `pnpm.cmd lint`: passed, `0 errors`, `71 warnings`.
- `pnpm.cmd test`: passed, `28` files, `163` tests.
- `pnpm.cmd exec tsc --noEmit`: passed.
- `pnpm.cmd build`: passed on Next.js `16.2.9`; `16/16` static pages generated.
- `pnpm.cmd e2e`: passed, `9` Chromium tests.
- `docker compose config`: passed.
- `python -m pytest`: passed, `215 passed`, `994 warnings`.
- `git diff --check`: passed.
- `python -m json.tool ai-cto/RUN_STATE.json`: passed.

## Risk Review

This materially improves production browser hardening but does not make CSP complete or perfect. Inline script/style allowances remain a known debt. Real production S3/CDN origins still need operator configuration through the new CSP env variables and live verification with the real asset host.

Product readiness remains `NOT_READY_FOR_PILOT` because founder/operator legal approval, real production S3/CDN verification, and pilot re-audit remain open.

## Follow-Up

- Mark RAI-017 completed in the backlog.
- Update current state and decisions.
- Integrate the approved task branch into `autonomous-integration`.
- Push the preserved task branch and updated integration branch.
- Begin RAI-018 pilot readiness re-audit from the updated integration branch.
- Do not merge into `main` or `ai-production-saas-upgrade`.
- Do not deploy.
