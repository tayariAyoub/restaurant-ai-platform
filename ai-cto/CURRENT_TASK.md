# Current CTO Task

## Task ID

`RAI-009`

## Title

Add critical backend smoke coverage for first-demo customer and owner flows.

## State

`APPROVED`

Implementation commit: `9e0fd82` - `Add demo flow smoke coverage`.

CTO decision: `APPROVED`.

## Problem

RestaurantAI has many focused backend and frontend tests, but there is no single smoke test that walks the first-demo path through mounted API routers: an owner logs in, a public restaurant page can load its live data, a guest creates a reservation, a guest places an order, the guest can track that order, and the owner dashboard can see the resulting operational work.

The backlog calls for end-to-end smoke coverage. The repository does not currently include Playwright, Cypress, or an E2E package script, so adding a browser E2E framework would be a larger tooling decision. The highest-value safe slice now is route-level smoke coverage using the existing FastAPI `TestClient` and real backend routers.

## Repository Evidence

- `.github/workflows/ci.yml` runs `python -m pytest` for backend and `pnpm run test` plus `pnpm run build` for frontend.
- `frontend/package.json` has Vitest scripts but no Playwright/Cypress/E2E script.
- `rg` found no frontend E2E/spec files for Playwright or Cypress.
- `backend/app/main.py` mounts `auth`, `public`, and `admin` routers under `settings.api_prefix`.
- `backend/app/api/auth.py` provides `/auth/login` and `/auth/me`.
- `backend/app/api/public.py` provides public restaurant details, reservation/contact creation, order creation, and order tracking.
- `backend/app/api/admin.py` provides owner dashboard, restaurant overview, reservations, and orders.
- Backend tests directly cover many route functions and services, but current evidence does not show one smoke test that proves the customer-to-owner demo path works through mounted routers.

## Affected Users

- Ayoub during first restaurant demos.
- Restaurant owners evaluating whether incoming orders and reservation requests appear in the dashboard after customers submit them.
- Public customers using the restaurant site to reserve, order, and track orders.

## Business Value

This reduces demo-break risk in the exact path a restaurant owner is likely to judge: public site loads, customer asks for a table, customer places an order, order tracking works, and the owner can log in and see the work in admin. It improves confidence without adding new product scope or changing user-facing behavior.

## Exact Scope

Add backend route-level smoke tests using existing dependencies:

- Mount the real `auth`, `public`, and `admin` routers on a test FastAPI app under `settings.api_prefix`.
- Use an in-memory SQLite database with realistic owner, restaurant, category, menu item, and theme data.
- Log in through `/api/auth/login`.
- Fetch `/api/auth/me` using the returned bearer token.
- Fetch `/api/restaurants/{slug}` and assert published restaurant/menu data is available.
- Create a reservation through `/api/restaurants/{slug}/reservations`.
- Create a pickup order through `/api/restaurants/{slug}/orders`.
- Track that order through `/api/restaurants/{slug}/orders/{public_id}`.
- Fetch `/api/admin/dashboard`, `/api/admin/restaurants-overview`, `/api/admin/restaurants/{id}/orders`, and `/api/admin/restaurants/{id}/reservations` with owner auth and assert the public submissions are visible.
- Mock notification sending/geocoding only where needed so smoke coverage does not depend on external services.
- Keep this as test coverage only unless a real bug is discovered during implementation.

Likely files:

- `backend/tests/test_demo_smoke.py`
- `ai-cto/IMPLEMENTATION_REPORT.md`
- `ai-cto/RUN_STATE.json`

## Acceptance Criteria

- A backend smoke test proves the first-demo happy path across auth, public, and admin routers.
- The test uses mounted API routes and HTTP requests, not direct calls to route functions.
- The test proves owner dashboard counts or lists reflect the reservation and order created through public routes.
- The test proves public order tracking can retrieve the newly created order by public ID.
- The test avoids external network/email/geocoding dependencies.
- No frontend UI, backend route path, auth API contract, public payload shape, database schema, migration, pricing, legal, domain/DNS, deployment, production secret, or customer communication change occurs.

## Tests Required

Run focused backend smoke validation:

```powershell
cd backend
python -m pytest tests/test_demo_smoke.py -q
```

Run full backend validation:

```powershell
cd backend
python -m pytest
```

Frontend validation is optional because this task should not touch frontend runtime code. If frontend files change, run:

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

- Do not add Playwright, Cypress, browser E2E tooling, or new dependencies in this task.
- Do not change runtime product behavior unless the smoke test exposes a real broken flow, and then keep the fix minimal.
- Do not redesign frontend/admin UI.
- Do not change route paths, request payload shapes, or response contracts.
- Do not change database schema or add migrations.
- Do not weaken authentication, authorization, tenant isolation, CSRF protection, security headers, rate limits, production config blockers, or tests.
- Do not merge into `main` or `ai-production-saas-upgrade`.
- Do not deploy, force-push, change pricing, legal documents, domains, DNS, production secrets, or contact customers.

## Risks

- A smoke test that duplicates existing unit assertions too closely would provide low value; it must prove the cross-router workflow.
- Route-level smoke coverage is not a substitute for future browser E2E coverage of the Next.js UI.
- If the test requires too much fixture setup, it could become brittle; keep fixture data realistic but small.
- If a real bug is discovered, scope must remain focused on preserving the first-demo path.

## Completion Evidence

Codex must provide:

- files changed;
- exact smoke path covered;
- tests added/updated;
- focused backend smoke test result;
- full backend test result;
- frontend test/build result if frontend files changed;
- whitespace and JSON validation results;
- implementation commit hash;
- CTO review decision;
- confirmation that the approved task branch was pushed and integrated into `autonomous-integration`;
- confirmation that no merge to `main` or `ai-production-saas-upgrade`, deployment, force-push, destructive operation, or founder-only action occurred.
