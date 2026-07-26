# Implementation Report

Task: RAI-009 - Add critical backend smoke coverage for first-demo customer and owner flows
Branch: autonomous/rai-009-demo-smoke-coverage
Engineer: Codex
Attempt: 1
Date: 2026-07-26

## Summary

Added a backend route-level smoke test that exercises the first-demo customer-to-owner path through mounted FastAPI routers:

1. Owner logs in through `/api/auth/login`.
2. Owner session is verified through `/api/auth/me`.
3. Public restaurant data loads through `/api/restaurants/smoke-bistro`.
4. Guest creates a reservation through `/api/restaurants/smoke-bistro/reservations`.
5. Guest creates a pickup order through `/api/restaurants/smoke-bistro/orders`.
6. Guest tracks the order through `/api/restaurants/smoke-bistro/orders/{public_id}`.
7. Owner dashboard, restaurant overview, orders, and reservations endpoints show the public submissions.

This is test coverage only. No runtime product behavior, route paths, schemas, database models, migrations, frontend UI, pricing, legal documents, deployment settings, secrets, or customer communication changed.

## Files Changed

- `backend/tests/test_demo_smoke.py`
- `ai-cto/IMPLEMENTATION_REPORT.md`
- `ai-cto/RUN_STATE.json`

## Smoke Path Covered

- `POST /api/auth/login`
- `GET /api/auth/me`
- `GET /api/restaurants/{slug}`
- `POST /api/restaurants/{slug}/reservations`
- `POST /api/restaurants/{slug}/orders`
- `GET /api/restaurants/{slug}/orders/{public_id}`
- `GET /api/admin/dashboard`
- `GET /api/admin/restaurants-overview`
- `GET /api/admin/restaurants/{id}/orders`
- `GET /api/admin/restaurants/{id}/reservations`

## Test Design

- Uses the real `auth`, `public`, and `admin` routers mounted under `/api`.
- Uses an in-memory SQLite database with one owner, one published restaurant, one theme, one menu category, and one available menu item.
- Uses the real login/token/auth dependency path.
- Mocks notification calls so no email/SMTP dependency is needed.
- Avoids browser E2E tooling or new dependencies, matching the scoped CTO task.

## Validation

Focused backend smoke test:

```powershell
cd backend
python -m pytest tests/test_demo_smoke.py -q
```

Result: passed, `1 passed`.

Full backend test suite:

```powershell
cd backend
python -m pytest
```

Result: passed, `199 passed`.

Frontend validation:

Not run. No frontend files changed.

Whitespace and JSON validation:

```powershell
git diff --check
python -m json.tool ai-cto/RUN_STATE.json
```

Result: passed.

## Risks And Notes

- This is route-level smoke coverage, not browser E2E coverage of the Next.js UI.
- Future Playwright/Cypress coverage remains a separate tooling decision.
- The new test intentionally keeps fixture data small to reduce brittleness.
- No founder-only action was performed.
