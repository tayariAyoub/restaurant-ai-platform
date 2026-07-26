# Current CTO Task

## Task ID

`RAI-015`

## Title

Add an owner-visible notification test email action.

## State

`READY_FOR_ENGINEERING`

## Problem

RestaurantAI can send email notifications for new public orders and reservation/contact requests, and RAI-006 shows whether SMTP notification configuration is present. However, restaurant owners still cannot prove from the dashboard that alerts actually reach the configured inbox before accepting real customer requests.

Missing an order or reservation is a first-pilot trust failure. The safest next step is a manual test-email action, not a database-backed notification center.

## Repository Evidence

- `backend/app/services/notifications.py` has `notify_new_order`, `notify_new_contact_request`, `send_notification`, `missing_notification_config`, and `send_email`.
- Public customer requests intentionally do not fail when notification config is missing or SMTP sending fails.
- `backend/app/services/admin_console.py` exposes `notification_health` with configured or missing-config state, but no deliverability test action.
- `backend/app/api/admin.py` exposes admin dashboard and restaurant operations, but no notification test endpoint.
- `frontend/app/admin/dashboard/page.tsx` renders `NotificationHealthPanel`, but the panel only displays status and has no test-send control.
- `frontend/app/admin/dashboard/page.test.tsx` covers visible notification health but not any owner action.
- `ai-cto/BACKLOG.md` lists notification delivery audit trail or test-email action as the highest safe blocker after founder-only legal and real S3 infrastructure work.

## Affected Users

- Restaurant owners preparing to accept real orders or reservations.
- Ayoub during first demos and pre-outreach checks.
- Operators configuring SMTP for a pilot restaurant.

## Business Value

A visible test-send action gives owners immediate confidence that RestaurantAI alerts reach staff before customers submit real requests. It reduces the chance of a silent failed inbox setup causing missed orders or table requests.

## Exact Scope

Allowed:

- Add a protected backend admin endpoint for sending one notification test email, for example `POST /admin/notifications/test-email`.
- Reuse existing SMTP notification configuration and the existing notification email sender.
- Return a small response with:
  - `sent`;
  - `status`;
  - `message`;
  - `missing_config`.
- Use statuses such as `sent`, `missing_config`, and `send_failed`.
- When configuration is missing, return a clear non-secret response without contacting SMTP.
- When SMTP sending fails, return a clear non-secret response and log the error without exposing passwords or secrets.
- Add a small button/action to the existing dashboard notification health panel.
- Show the owner a clear success, missing-config, or failed-send result.
- Add focused backend and frontend tests.
- Update documentation only if needed for the new local/admin command behavior.

Not allowed:

- Do not add a database table, Alembic migration, notification center, queue, background worker, SMS, payments, or billing feature.
- Do not change public order/reservation notification semantics.
- Do not make customer requests fail because notification sending fails.
- Do not expose SMTP passwords, usernames, tokens, or secrets in API responses, UI, or logs.
- Do not make the endpoint public.
- Do not redesign the admin dashboard.
- Do not change authentication, authorization, CORS, CSRF, tenant isolation, pricing, legal documents, domains, deployment, or production secrets.
- Do not merge into `main` or `ai-production-saas-upgrade`.
- Do not deploy.

## Acceptance Criteria

1. A protected admin POST endpoint exists for a notification test email.
2. The endpoint uses existing admin authentication and is not reachable through public customer routes.
3. Missing SMTP notification config returns `sent: false`, `status: "missing_config"`, safe missing config names, and does not call SMTP.
4. Configured SMTP sends one plain-text test email through the existing email sender and returns `sent: true`, `status: "sent"`.
5. SMTP sending failure returns `sent: false`, `status: "send_failed"`, logs a clear generic error, and does not expose secrets.
6. The dashboard notification health panel includes a small test-email action when alerts are configured.
7. The dashboard shows the result of the test action.
8. Existing public order and reservation notification behavior is unchanged.
9. Backend tests cover missing config, successful send, and send failure.
10. Frontend tests cover the configured test action and the missing-config disabled/guidance state.
11. Relevant backend and frontend validation passes.

## Tests Required

Backend:

```powershell
cd backend
python -m pytest tests/test_admin_console.py
python -m pytest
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

Final checks:

```powershell
git diff --check
python -m json.tool ai-cto/RUN_STATE.json
```

## Risks

- A test email could be mistaken for a real customer notification if the subject/body are not explicit.
- SMTP exceptions can sometimes include operational details; responses and UI must stay generic and non-secret.
- A new unsafe admin POST relies on existing cookie-auth CSRF origin protection in mounted app deployments.
- The current notification config is global, not per restaurant, so this action verifies the configured operator inbox, not restaurant-specific routing.

## Completion Evidence

Codex must write `ai-cto/IMPLEMENTATION_REPORT.md` with:

- files changed;
- backend endpoint path and response shape;
- email subject/body summary;
- frontend UI behavior;
- tests added or updated;
- exact validation commands and results;
- confirmation that no schema, migration, public notification behavior, secrets, merge to protected branches, or deployment occurred.
