# Current CTO Task

## Task ID

`RAI-006`

## Title

Show owner-visible email notification health on the admin dashboard.

## State

`APPROVED`

Implementation commit: `6903b2b` - `Show dashboard notification health`.

CTO decision: `APPROVED`.

## Problem

RestaurantAI can create public orders and reservation/contact requests, and RAI hardening added email notifications when SMTP configuration is present. If SMTP configuration is missing or incomplete, the customer request still succeeds and the backend logs the issue, but the restaurant owner/admin dashboard does not show whether email alerts are actually configured.

For a restaurant pilot, missing an order or table request is a major trust failure. Owners need a visible dashboard signal that new requests are saved in RestaurantAI but email alerts may not be active.

## Repository Evidence

- `backend/app/services/notifications.py` sends order and reservation/contact emails only when `SMTP_HOST`, `SMTP_FROM_EMAIL`, and `NOTIFICATION_TO_EMAIL` are configured.
- `missing_notification_config()` returns the missing notification configuration keys.
- Public order/reservation tests in `backend/tests/test_tenant_safety.py` prove missing notification config does not break customer requests and only logs.
- `backend/app/services/admin_console.py` builds `DashboardStats` for `/admin/dashboard`.
- `backend/app/schemas.py` defines `DashboardStats` without notification health.
- `frontend/app/admin/dashboard/page.tsx` already renders owner and super-admin dashboard status cards from `/admin/dashboard`.
- `frontend/lib/types.ts` defines the matching `DashboardStats` frontend type.
- No existing dashboard page test file was found.

## Affected Users

- Restaurant owners relying on email alerts for new orders and reservation requests.
- Super admins responsible for setting up restaurant pilots.
- Ayoub during demos and first pilots, because notification misconfiguration must be visible before it becomes a missed-order incident.

## Business Value

This makes the existing notification feature operationally trustworthy. It turns a hidden backend log into an owner-visible action item before real customers depend on it.

## Exact Scope

Implement a small notification health signal:

- Add a backend notification health summary derived from existing notification config, without exposing secrets.
- Include the summary in `DashboardStats`.
- Show a compact dashboard panel/banner for owners and admins:
  - green/ready when required email notification config is present;
  - amber/warning when required config is missing;
  - explain that orders/reservations are still saved in the dashboard even when email alerts are not active;
  - list only safe missing environment variable names, not values.
- Add backend tests for configured and missing notification health.
- Add focused frontend dashboard tests for warning and configured states.

Likely files:

- `backend/app/services/notifications.py`
- `backend/app/services/admin_console.py`
- `backend/app/schemas.py`
- `backend/tests/test_admin_console.py`
- `frontend/lib/types.ts`
- `frontend/app/admin/dashboard/page.tsx`
- `frontend/app/admin/dashboard/page.test.tsx`
- `ai-cto/IMPLEMENTATION_REPORT.md`
- `ai-cto/RUN_STATE.json`

## Acceptance Criteria

- `/admin/dashboard` includes non-secret notification health data.
- Missing SMTP notification config is visible in the admin dashboard with clear fallback guidance.
- Configured SMTP notification state is visible as ready/healthy.
- No SMTP usernames/passwords or secret values are exposed.
- Existing order/reservation creation behavior is unchanged.
- No new notification channels, SMS, payments, database schema, migrations, pricing, legal, deployment, domains, DNS, or customer communication changes.

## Tests Required

Run focused backend tests:

```powershell
cd backend
python -m pytest tests/test_admin_console.py
```

Run focused frontend tests:

```powershell
cd frontend
pnpm.cmd test -- dashboard
```

Run full backend tests:

```powershell
cd backend
python -m pytest
```

Run full frontend tests and build:

```powershell
cd frontend
pnpm.cmd test
pnpm.cmd build
```

## Prohibited Unrelated Changes

- Do not add SMS, push notifications, webhooks, or a notification center.
- Do not change public order/reservation payloads or behavior.
- Do not expose SMTP credentials or secret values.
- Do not add database schema or migrations.
- Do not redesign the dashboard.
- Do not touch pricing, legal pages, domains, DNS, deployment, secrets, or customer communication.
- Do not merge into `main` or `ai-production-saas-upgrade`.
- Do not deploy or force-push.

## Risks

- Dashboard API shape changes must stay backward-compatible enough for frontend updates in the same branch.
- The warning copy must be operationally useful without exposing infrastructure secrets to restaurant owners.
- Tests must not depend on real SMTP or environment secrets.

## Completion Evidence

Codex must provide:

- files changed;
- exact dashboard notification health fields;
- tests added/updated;
- validation command results;
- frontend build result;
- final git status;
- implementation commit hash;
- confirmation that the task branch was integrated into `autonomous-integration` only after CTO approval;
- note that no merge to `main` or `ai-production-saas-upgrade`, deployment, force-push, destructive operation, or founder-only action occurred.
