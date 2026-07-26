# CTO Review

Task: RAI-014 - Add browser E2E smoke coverage

Branch: `autonomous/rai-014-browser-e2e-smoke`

Implementation commit reviewed: `a996d77`

Review date: 2026-07-26

Decision: `APPROVED`

Product readiness verdict after this task: `NOT_READY_FOR_PILOT`

## Review Evidence

- Inspected the committed diff against `autonomous-integration`.
- Confirmed the change is limited to frontend E2E tooling/specs, CI, README, `.gitignore`, Vitest test collection, and CTO evidence files.
- Confirmed no backend code, API contracts, database schema, auth implementation, tenant isolation, legal text, pricing, production secrets, deployment, or UI redesign changed.
- Confirmed no real backend, real credentials, or customer data is required by the E2E smoke.

## E2E Coverage Review

Public browser smoke:

- `/restaurants/bella-napoli` renders in Chromium.
- Menu and reservation links are visible.
- Menu navigation reaches `/restaurants/bella-napoli/menu`.
- Menu content renders.
- `/impressum` and `/datenschutz` render.
- Mobile viewport shows `Mobile Schnellaktionen` with menu, reservation, and phone actions.

Admin browser smoke:

- `/admin/login` renders.
- Demo credential helpers are hidden by default.
- Mocked login failure shows a visible error.
- Mocked login success reaches `/admin/dashboard`.
- Mocked dashboard/admin endpoints render the owner empty state instead of crashing.

The admin mocks are acceptable for this task because backend route correctness is covered by backend tests and RAI-009 route-level smoke coverage. RAI-014 is specifically a browser integration/hydration/navigation gate.

## Tooling And CI Review

- `@playwright/test@1.62.0` is pinned.
- `pnpm e2e` runs `playwright test`.
- Playwright uses Chromium only, which is appropriate for a first smoke gate.
- The web server command builds the Next standalone app, copies `.next/static` and `public` into `.next/standalone`, then runs `node .next/standalone/server.js`.
- E2E-only environment enables explicit demo fallback and disables visible demo credentials.
- CI installs Chromium and runs `pnpm run e2e` after the existing frontend build.
- Existing frontend CI gates remain: install, lint, unit tests, build.
- Vitest is scoped to existing `*.test.ts(x)` unit/component tests, while Playwright owns `e2e/*.spec.ts`.

## Validation Reviewed

Install and browser:

- `pnpm.cmd install --frozen-lockfile`: passed.
- `pnpm.cmd exec playwright install chromium`: passed.
- Chromium evidence: Chrome for Testing `151.0.7922.34`, Playwright Chromium build `1234`.

Frontend lint:

- `pnpm.cmd lint`: passed with `0 errors`, `71 warnings`.

Frontend tests:

- Initial `pnpm.cmd test`: failed because Vitest collected Playwright specs.
- After `vitest.config.ts` include fix, `pnpm.cmd test`: passed, `27 files`, `156 tests`.

TypeScript:

- `pnpm.cmd exec tsc --noEmit`: passed.

Production build:

- `pnpm.cmd build`: passed, `16/16` static pages.

E2E:

- Initial `pnpm.cmd e2e` with `next start`: passed but emitted a standalone-output warning.
- Direct standalone attempt failed because static assets were not copied into `.next/standalone`, which correctly exposed an unhydrated login page.
- Final `pnpm.cmd e2e`: passed, `6 passed`, `47.3s`.

Housekeeping:

- `git diff --check`: passed with only line-ending normalization warning for `.gitignore`.
- `python -m json.tool ai-cto/RUN_STATE.json`: passed.

Backend:

- Not required. No backend files changed.

## Risk Review

This closes the browser E2E smoke coverage gap at a first useful level. It does not replace full end-to-end testing against a live backend, real restaurant data, real S3 storage, or production infrastructure.

The explicit demo fallback is constrained to the Playwright web server process and does not re-enable silent production fallback by default. The generated `frontend/test-results/` folder remains ignored and out of Git.

The product remains `NOT_READY_FOR_PILOT` because legal/operator approval, real S3 environment setup, and live production-like infrastructure verification remain unresolved.

## Follow-Up Required

- Integrate RAI-014 into `autonomous-integration`.
- Preserve the RAI-014 task branch for founder review.
- Do not merge into `main` or `ai-production-saas-upgrade`.
- Do not deploy.
- Next safe autonomous task should avoid founder-only legal/S3 setup unless Ayoub provides required inputs; likely candidates are notification test-send/audit trail or targeted lint warning reduction.
