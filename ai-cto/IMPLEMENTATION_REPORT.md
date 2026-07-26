# Implementation Report

Task: RAI-014 - Add browser E2E smoke coverage

Branch: `autonomous/rai-014-browser-e2e-smoke`

Engineer: Codex

Attempt: 1

Date: 2026-07-26

## Summary

Added a small Playwright Chromium smoke suite for production-built frontend browser coverage. The smoke covers public restaurant rendering/navigation, legal routes, the mobile quick-action bar, admin login rendering, login error handling, and a mocked successful login into the dashboard empty state.

No backend code, API contracts, real credentials, production deployment, or UI redesigns were changed.

## Files Changed

- `.github/workflows/ci.yml`
- `.gitignore`
- `README.md`
- `ai-cto/CURRENT_TASK.md`
- `ai-cto/IMPLEMENTATION_REPORT.md`
- `ai-cto/RUN_STATE.json`
- `frontend/e2e/admin-login.spec.ts`
- `frontend/e2e/public-restaurant.spec.ts`
- `frontend/package.json`
- `frontend/playwright.config.ts`
- `frontend/pnpm-lock.yaml`
- `frontend/vitest.config.ts`

## Playwright Setup

Added:

```text
@playwright/test@1.62.0
```

Added frontend script:

```json
"e2e": "playwright test"
```

Playwright config:

- Chromium-only project.
- Base URL: `http://127.0.0.1:3100`.
- Web server command builds the Next.js app, copies `.next/static` and `public` into `.next/standalone`, then starts `node .next/standalone/server.js`.
- E2E-only web server environment sets:
  - `NEXT_PUBLIC_DEMO_FALLBACK=true`;
  - `NEXT_PUBLIC_SHOW_DEMO_CREDENTIALS=false`;
  - `NEXT_PUBLIC_AUTH_COOKIE_ENABLED=false`;
  - `BACKEND_INTERNAL_URL=`;
  - `HOSTNAME=127.0.0.1`;
  - `PORT=3100`.

The explicit demo fallback is limited to the Playwright smoke process. It does not change default production fallback behavior.

## E2E Coverage Added

`frontend/e2e/public-restaurant.spec.ts` covers:

- `/restaurants/bella-napoli` renders a Bella Napoli heading in Chromium;
- menu and reservation links are visible;
- clicking the menu link reaches `/restaurants/bella-napoli/menu`;
- menu content such as Margherita or Burrata Pugliese renders;
- `/impressum` renders;
- `/datenschutz` renders;
- mobile viewport `390x844` shows the `Mobile Schnellaktionen` quick-action bar with menu, table, and phone actions.

`frontend/e2e/admin-login.spec.ts` covers:

- `/admin/login` renders the login form;
- demo credential helpers are hidden by default;
- mocked `/api/auth/login` `401` response shows `Invalid email or password`;
- mocked login success stores a token, redirects to `/admin/dashboard`, and reaches a dashboard empty state;
- mocked admin endpoints:
  - `/api/auth/login`;
  - `/api/auth/me`;
  - `/api/admin/dashboard`;
  - `/api/admin/restaurants-overview`.

The admin smoke uses browser network route mocks and does not require a real backend or real credentials.

## CI Changes

Frontend CI now runs after the existing build:

```yaml
- name: Install Playwright Chromium
  run: pnpm exec playwright install --with-deps chromium

- name: Run frontend browser smoke
  run: pnpm run e2e
```

Existing CI frontend gates remain in place:

- install;
- lint;
- unit tests;
- build.

## Vitest Separation

`frontend/vitest.config.ts` now limits Vitest collection to:

```ts
include: ["**/*.test.ts", "**/*.test.tsx"]
```

Reason: Vitest initially collected the new Playwright `e2e/*.spec.ts` files and failed before running unit tests. Existing frontend unit/component tests already use the `*.test.ts(x)` naming convention, so this separates unit and E2E gates without dropping existing test coverage.

## Validation

Dependency/install:

```powershell
cd frontend
pnpm.cmd install --frozen-lockfile
pnpm.cmd exec playwright install chromium
```

Results:

- frozen install passed, already up to date;
- Chromium installed successfully;
- Playwright downloaded Chrome for Testing `151.0.7922.34`, Chromium build `1234`.

Frontend lint:

```powershell
pnpm.cmd lint
```

Result: passed with `0 errors`, `71 warnings`.

Frontend unit/component tests:

```powershell
pnpm.cmd test
```

Initial result: failed because Vitest collected Playwright specs.

Fix: added `include: ["**/*.test.ts", "**/*.test.tsx"]` to `vitest.config.ts`.

Final result: passed, `27 files`, `156 tests`.

TypeScript:

```powershell
pnpm.cmd exec tsc --noEmit
```

Result: passed.

Production build:

```powershell
pnpm.cmd build
```

Result: passed. Next.js generated `16/16` static pages.

Browser E2E smoke:

```powershell
pnpm.cmd e2e
```

Initial result: passed with `next start`, but Next warned that `output: "standalone"` should use `node .next/standalone/server.js`.

Follow-up result: failed when switching directly to standalone because static assets were not copied into `.next/standalone`, leaving the login page unhydrated.

Fix: Playwright web server now copies `.next/static` and `public` into `.next/standalone` before launching `node .next/standalone/server.js`.

Final result: passed, `6 passed`, `47.3s`.

Final housekeeping:

```powershell
git diff --check
python -m json.tool ai-cto/RUN_STATE.json
```

Result: passed. Git emitted a line-ending normalization warning for `.gitignore`, but no whitespace errors.

## Generated Artifacts

Playwright generated `frontend/test-results/` locally. The shell policy blocked recursive deletion of that folder, so `.gitignore` now ignores:

- `playwright-report/`;
- `test-results/`.

The generated folder remains ignored and is not part of the commit.

## Risks And Notes

- The smoke is Chromium-only by design.
- Admin backend behavior is mocked here; backend correctness remains covered by backend tests and route-level smoke tests.
- The public route uses explicit demo fallback for deterministic browser coverage and does not prove live backend availability.
- Browser installation will add CI time.
- Legal/operator approval and real S3 environment verification remain unresolved.

## Founder-Only And Safety Confirmation

- No backend code was changed.
- No real backend credentials were used.
- No customer contact occurred.
- No legal text was changed.
- No production deployment was performed.
- No merge into `main` or `ai-production-saas-upgrade` was performed.
- No force-push was performed.

## Implementation Commit

This report is included in the implementation commit for RAI-014. The final commit hash will be recorded after commit and CTO review.
