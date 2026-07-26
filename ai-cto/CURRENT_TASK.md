# Current CTO Task

## Task ID

`RAI-014`

## Title

Add browser E2E smoke coverage for critical public and admin UI paths.

## State

`READY_FOR_ENGINEERING`

## Problem

RestaurantAI has backend route-level smoke coverage and frontend component tests, but no real browser E2E quality gate. RAI-010 identified this as a remaining pilot-risk gap: component tests can pass while production-built routing, hydration, navigation, responsive layout, or admin login behavior breaks in a browser.

Legal/operator approval and real S3 environment verification are higher business risks, but they require founder/operator inputs. Browser E2E smoke is the highest safe autonomous coding task available now.

## Repository Evidence

- `frontend/package.json` has Vitest scripts but no Playwright/Cypress/browser E2E script.
- `.github/workflows/ci.yml` runs frontend lint, tests, and build, but no browser smoke.
- `frontend/app/restaurants/[slug]/restaurantPageData.ts` supports explicit production demo fallback through `NEXT_PUBLIC_DEMO_FALLBACK=true`.
- `frontend/app/admin/login/page.tsx` submits to `/api/auth/login` through the frontend API helper, so browser route mocks can cover login behavior without a real backend.
- `frontend/app/admin/dashboard/page.tsx` and `AdminShell.tsx` load admin endpoints through `/api/...`, so minimal route mocks can prove dashboard rendering without live credentials.

## Affected Users

- Restaurant owner prospects seeing the public website in a browser.
- Ayoub during demos and pre-outreach checks.
- Engineers relying on CI to catch broken production routing or hydration.

## Business Value

A small browser smoke catches high-impact UI integration failures before founder demos: public restaurant page not rendering, broken legal/customer navigation, login page regressions, and admin dashboard crashes after login.

## Exact Scope

Allowed:

- Add Playwright for Chromium-only smoke tests.
- Add a minimal `e2e` script in the frontend.
- Add Playwright config using the production-built Next.js app.
- Add deterministic browser tests for:
  - public Bella Napoli restaurant route;
  - menu/reservation/contact/legal navigation or direct route checks;
  - mobile quick-action visibility on a mobile viewport;
  - admin login page rendering without demo credentials by default;
  - admin login error handling through mocked `/api/auth/login`;
  - admin login success redirect to a mocked dashboard shell/empty state.
- Use browser network route mocks for admin endpoints.
- Update frontend CI to install Chromium and run the E2E smoke after the production build.
- Update README with the local command only if needed.

Not allowed:

- Depend on a real backend service or real credentials.
- Add broad visual snapshot testing.
- Rewrite public or admin UI.
- Weaken existing lint/tests/build.
- Skip existing frontend tests.
- Add multiple browsers unless Chromium-only is already stable.
- Add flaky time-based waits.
- Merge into `main` or `ai-production-saas-upgrade`.
- Deploy.

## Acceptance Criteria

1. `pnpm e2e` runs Playwright Chromium smoke tests.
2. Playwright starts or reuses the production-built frontend.
3. The public restaurant smoke proves the Bella Napoli page renders in a browser.
4. The public smoke proves at least one restaurant sub-route or legal route renders.
5. The mobile smoke proves the mobile quick-action bar is visible at a mobile viewport.
6. The admin smoke proves login form rendering and default demo-credential hiding.
7. The admin smoke proves a backend login error is visible to the user.
8. The admin smoke proves mocked login success reaches a dashboard page state without crashing.
9. CI installs the required Playwright browser and runs the E2E smoke after frontend build.
10. Existing frontend lint, tests, TypeScript check, and production build still pass.
11. Backend tests are not required unless backend files change.

## Tests Required

Frontend:

```powershell
cd frontend
pnpm.cmd install --frozen-lockfile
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

Backend tests are not required unless backend or shared operational files change.

## Risks

- Playwright browser installation can add CI time.
- E2E tests can become flaky if they depend on animations, network, timing, or backend state.
- Production demo fallback must remain explicit and must not re-enable silent production fallback.
- Mocked admin endpoints prove frontend behavior, not backend correctness; backend correctness remains covered separately.

## Completion Evidence

Codex must write `ai-cto/IMPLEMENTATION_REPORT.md` with:

- files changed;
- Playwright version and install evidence;
- E2E routes covered;
- admin mocks used;
- CI changes;
- validation commands and exact results;
- warnings or flake risks;
- confirmation that no backend, real credentials, merge, or deployment occurred.
