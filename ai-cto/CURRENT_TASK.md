# Current CTO Task

## Task ID

`RAI-019`

## Title

Prepare a complete local founder-inspection demo.

## State

`READY_FOR_ENGINEERING`

## Problem

RAI-018 concluded that RestaurantAI is not ready for a hosted real-restaurant pilot, but it is ready for a founder-led local/private demo with prechecks. Ayoub now needs a clear, verified way to open the existing product from three perspectives:

- restaurant customer;
- restaurant owner;
- RestaurantAI platform administrator.

The repository already contains local Docker setup, seeded Bella Napoli demo data, local demo owner/admin accounts, public restaurant routes, admin routes, smoke tests, and quality gates. The missing piece is not another feature. The missing piece is a reliable founder inspection path with exact commands, URLs, credentials, checklists, limitations, and live local validation evidence.

## Repository Evidence

- `docker-compose.yml` runs PostgreSQL/pgvector, backend, and frontend with local ports `5432`, `8000`, and `3000`.
- `.env.example` intentionally enables local demo behavior:
  - `SEED_DEMO_DATA=true`;
  - `AUTO_MIGRATE_ON_STARTUP=true`;
  - `NEXT_PUBLIC_SHOW_DEMO_CREDENTIALS=true`;
  - `STORAGE_PROVIDER=local`.
- `backend/app/services/seed.py` seeds:
  - super-admin user from `ADMIN_EMAIL` / `ADMIN_PASSWORD`;
  - restaurant-owner user from `DEMO_OWNER_EMAIL` / `DEMO_OWNER_PASSWORD`;
  - Bella Napoli at slug `bella-napoli`;
  - menu categories/items, images, FAQs, and restaurant knowledge.
- `backend/app/core/config.py` prevents demo seed data and legacy startup schema mutation in production.
- Public routes exist under `frontend/app/restaurants/[slug]/` for home, menu, reservations, gallery, contact, events, and order tracking.
- Admin routes exist under `frontend/app/admin/` for login, dashboard, restaurants, users, builder, restaurant edit, menu, images, chatbot, orders, reservations, and customers.
- `backend/tests/test_demo_smoke.py` proves the core customer-to-owner API path: owner login, public restaurant details, reservation creation, pickup order creation, order tracking, dashboard counts, owner restaurant overview, owner orders, and owner reservations.
- RAI-014 Playwright smoke tests cover public Bella Napoli rendering, menu navigation, legal pages, mobile quick actions, admin login rendering, login error behavior, and production CSP.
- RAI-015 added a protected dashboard test-email action returning safe `sent`, `missing_config`, or `send_failed` states.
- RAI-018 records founder-led local/private demo readiness as `READY_WITH_PRECHECKS` and hosted pilot readiness as `NOT_READY`.

## Affected Users

- Ayoub, because he needs to inspect and demo the current product without reverse-engineering routes or credentials.
- Restaurant owners in future demos, because the product should be shown through a controlled, honest flow rather than random navigation.
- Future CTO/Codex cycles, because demo readiness needs reproducible local evidence.

## Business Value

A founder inspection demo lets Ayoub confidently evaluate and show RestaurantAI now, while clearly separating demo-ready local behavior from hosted pilot blockers. This supports outreach and product judgment without pretending the platform is production-deployed.

## Exact Scope

Allowed:

- Create `docs/FOUNDER_INSPECTION_GUIDE.md`.
- Document exact Windows start, stop, reset, and restart commands.
- Document exact local customer, owner, platform-admin, backend health, readiness, and API documentation URLs.
- Document local-only restaurant-owner and super-admin demo credentials from `.env.example`.
- Provide step-by-step inspection checklists for customer, owner, and platform admin personas.
- Clearly label implemented, partial, and missing inspection areas.
- Document local-demo limitations: no production deployment, no final legal content, no real SMTP unless configured, no real S3/CDN unless configured, no real customer data.
- Verify the demo path with Docker and runtime smoke checks.
- Fix only blockers that prevent inspection of an existing core flow.
- Add regression tests for any product-code fix.
- Update CTO operating files with accurate RAI-019 evidence.

Not allowed:

- Do not redesign public, admin, or theme UI.
- Do not add billing, payments, domains, DNS, legal facts, customer communication, or deployment.
- Do not configure real SMTP, OpenAI, S3, production secrets, or paid infrastructure.
- Do not weaken authentication, authorization, CSRF, tenant isolation, rate limiting, storage validation, or production safety checks.
- Do not change database schema unless a verified inspection blocker makes it unavoidable.
- Do not perform broad refactors.
- Do not touch `main` or `ai-production-saas-upgrade`.
- Do not start RAI-020.

## Acceptance Criteria

1. `docs/FOUNDER_INSPECTION_GUIDE.md` exists and gives Ayoub one clear local Docker demo workflow.
2. The guide includes exact Windows commands for:
   - starting the demo;
   - stopping without deleting data;
   - resetting only local demo containers/volumes with a clear warning;
   - restarting a clean demo.
3. The guide includes exact local URLs for:
   - customer homepage;
   - menu/order page;
   - reservation page;
   - contact page;
   - gallery page;
   - events page;
   - owner login;
   - owner dashboard;
   - owner restaurant management pages;
   - platform-admin login;
   - platform-admin dashboard;
   - platform users and restaurants views;
   - backend health;
   - backend readiness;
   - API docs.
4. The guide documents local demo credentials separately for:
   - restaurant owner;
   - platform super-admin.
5. The guide includes three persona checklists:
   - customer;
   - restaurant owner;
   - platform administrator.
6. The guide clearly labels partial/missing local-demo capabilities and later infrastructure requirements.
7. Docker Compose config renders successfully.
8. An isolated local Docker startup is verified where practical without deleting default local volumes.
9. Runtime smoke checks verify:
   - backend health;
   - backend readiness;
   - public Bella Napoli API or page;
   - frontend Bella Napoli page;
   - restaurant-owner login;
   - platform-admin login;
   - customer reservation creation;
   - customer pickup order creation;
   - public order tracking;
   - owner visibility of the created reservation/order;
   - notification test-email safe missing-config behavior when SMTP is not configured.
10. Frontend lint, frontend unit tests, TypeScript, frontend production build, Playwright E2E, `git diff --check`, and `RUN_STATE.json` validation pass or any failure is honestly reported and blocking.
11. If no backend files change, full backend pytest is optional but the existing backend smoke/tenant checks should be run or cited with fresh evidence.

## Tests Required

Always:

```powershell
git status --short --branch
docker compose config
git diff --check
python -m json.tool ai-cto\RUN_STATE.json
```

Frontend:

```powershell
cd frontend
pnpm.cmd lint
pnpm.cmd test
pnpm.cmd exec tsc --noEmit
pnpm.cmd build
pnpm.cmd e2e
```

Backend/API smoke:

```powershell
cd backend
python -m pytest tests/test_demo_smoke.py tests/test_tenant_safety.py
```

Runtime local demo:

```powershell
docker compose --project-name restaurantai-rai019-smoke --env-file .env.example up --build -d
```

Then check health, readiness, customer page/API, owner login, admin login, reservation creation, order creation, order tracking, owner visibility, and notification test-email behavior using local HTTP requests.

If backend files change, run:

```powershell
cd backend
python -m pytest
```

## Prohibited Unrelated Changes

- No visual redesign.
- No new optional product feature.
- No legal text finalization.
- No production deployment or production environment mutation.
- No protected branch merge.
- No force-push.
- No broad dependency upgrades.
- No disabling tests or quality gates.

## Risks

- Overclaiming admin/platform capabilities would mislead Ayoub and restaurant owners.
- Reset commands can delete local demo data if not clearly warned.
- Docker port conflicts may require stopping/reusing existing local containers.
- Real SMTP/S3/OpenAI behavior cannot be promised without operator configuration.

## Completion Evidence

Codex must write `ai-cto/IMPLEMENTATION_REPORT.md` with:

- files changed;
- repository evidence inspected;
- exact guide URL/path;
- exact local demo URLs and credentials;
- Docker config/startup evidence;
- runtime smoke evidence;
- frontend/backend validation command results;
- any product-code fixes and tests, if needed;
- local-demo limitations;
- final Git status;
- confirmation that no protected branch, production deployment, legal content, secrets, customer communication, destructive operation, or unrelated feature work occurred.
