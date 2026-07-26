# Current CTO Task

## Task ID

`RAI-007`

## Title

Strengthen reservation/contact validation and reservation status integrity.

## State

`APPROVED`

Implementation commit: `d2ec0f5` - `Harden reservation contact validation`.

CTO decision: `APPROVED`.

## Problem

RestaurantAI can receive public reservation/contact requests, but the backend still accepts loose reservation/contact strings and arbitrary admin reservation status values. The frontend guides customers through reasonable forms, yet direct API clients can submit whitespace-only names, overlong text fields, malformed date/time strings, or arbitrary reservation statuses.

For a first restaurant pilot, reservation records must be clean enough for an owner to act on. Bad payloads should fail before they become noisy admin data, while valid current public forms must keep working.

## Repository Evidence

- `backend/app/models.py` stores `ContactRequest.name`, `email`, `phone`, `party_size`, `requested_at`, `message`, and `status`; `requested_at` is a `String(80)` and `status` defaults to `"new"`.
- `backend/app/schemas.py` defines `ContactCreate` with `name: str`, `email: EmailStr`, optional `phone`, bounded `party_size`, loose `requested_at: str`, and loose `message: str`.
- `backend/app/schemas.py` defines `ReservationStatusUpdate.status` as a plain string.
- `backend/app/api/public.py` creates reservation/contact rows from `ContactCreate` and already enforces `reservations_enabled`.
- `backend/app/services/guest_activity.py` scopes reservation status updates to the owner restaurant, but stores whatever status string it receives.
- `frontend/components/RestaurantSite.tsx`, `frontend/components/public/restaurant/ImmersiveRestaurantExperience.tsx`, `frontend/components/public/restaurant/ReservationPanel.tsx`, `frontend/components/public/restaurant/WiseAyoTheme.tsx`, and `frontend/app/contact/page.tsx` contain public reservation/contact forms that post the existing payload shape.
- `frontend/components/admin/RestaurantEditor.tsx` uses the reservation statuses `new`, `confirmed`, `declined`, and `completed`.
- `backend/tests/test_tenant_safety.py` already covers reservation tenant scoping, disabled-reservation rejection, successful reservation creation, and notifications, but not malformed reservation/contact data or arbitrary status values.
- Existing Alembic schema stores `requested_at` as a string, so normalized date/time columns would require a migration and are outside this small hardening slice.

## Affected Users

- Restaurant owners reviewing table/contact requests in the admin dashboard.
- Customers submitting public reservation/contact forms.
- Ayoub during restaurant demos, because messy or impossible reservation records reduce trust quickly.

## Business Value

This improves the trustworthiness of a core customer conversion path. Clean reservation/contact data makes owner follow-up easier and reduces the risk that API bypasses or bad form input pollute the pilot restaurant's request queue.

## Exact Scope

Implement a small validation hardening slice:

- Normalize public reservation/contact payload strings by trimming whitespace before storage.
- Require a useful customer name and preserve `EmailStr` email validation.
- Keep `party_size` within the existing 1 to 100 range.
- Bound optional public text fields so they fit the existing database columns and do not allow unbounded message bodies:
  - `phone` must fit the current column and remain optional.
  - `requested_at` must fit the current column and remain optional for legacy contact compatibility.
  - `message` must be capped to a practical plain-text length.
- Reject machine-readable past reservation date/time values when they are clearly parseable as ISO/date/datetime-local input.
- Preserve backward compatibility for existing natural-language `requested_at` values such as `Friday 19:00` until a future migration introduces structured reservation date/time fields.
- Restrict reservation status updates to the owner UI's existing statuses: `new`, `confirmed`, `declined`, and `completed`.
- Normalize accepted reservation status updates to lowercase.
- Add light frontend guardrails matching the backend where safe, without changing the public API route or payload shape.
- Add backend and frontend tests for the changed behavior.

Likely files:

- `backend/app/schemas.py`
- `backend/app/services/guest_activity.py`
- `backend/tests/test_tenant_safety.py`
- `frontend/components/RestaurantSite.tsx`
- `frontend/components/public/restaurant/ImmersiveRestaurantExperience.tsx`
- `frontend/components/public/restaurant/ReservationPanel.tsx`
- `frontend/components/public/restaurant/WiseAyoTheme.tsx`
- `frontend/app/contact/page.tsx`
- focused frontend tests as needed
- `ai-cto/IMPLEMENTATION_REPORT.md`
- `ai-cto/RUN_STATE.json`

## Acceptance Criteria

- Public reservation/contact creation trims name, email, phone, requested date/time, and message before storing.
- Whitespace-only or one-character customer names are rejected.
- Overlong phone, requested date/time, or message values are rejected before database write.
- Clearly past ISO/date/datetime-local reservation times are rejected.
- Existing natural-language requested times such as `Friday 19:00` still work.
- Existing valid classic and Wise & Ayo reservation form payloads still work.
- Reservation status updates accept only `new`, `confirmed`, `declined`, and `completed`.
- Accepted status updates are stored in lowercase.
- Tenant isolation and disabled-reservation behavior from earlier tasks remain unchanged.
- No database schema or Alembic migration is added.
- No public route path, order payload, admin redesign, pricing, legal, deployment, domain/DNS, payment, customer communication, or production secret behavior changes.

## Tests Required

Run focused backend tests:

```powershell
cd backend
python -m pytest tests/test_tenant_safety.py
```

Run focused frontend tests covering reservation forms:

```powershell
cd frontend
pnpm.cmd test -- RestaurantSite.test.tsx WiseAyoTheme.test.tsx
```

Run full backend tests:

```powershell
cd backend
python -m pytest
```

Run full frontend tests and build if frontend files changed:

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

- Do not add a reservations availability engine, calendars, table inventory, duplicate detection, payments, SMS, notification center, or CRM workflow.
- Do not add database schema or migrations for this task.
- Do not change public API route paths or order/reservation payload shape.
- Do not touch demo theme visual design beyond safe form attributes/validation.
- Do not weaken existing tests, auth, tenant isolation, notification behavior, production config blockers, or rate limiting.
- Do not merge into `main` or `ai-production-saas-upgrade`.
- Do not deploy, force-push, change pricing, legal documents, domains, DNS, production secrets, or contact customers.

## Risks

- Date/time validation can reject legitimate text if too aggressive, so parseable past dates should be rejected while current natural-language strings remain accepted.
- Frontend tests using fixed dates must use stable future dates.
- Tight phone validation could reject valid international phone formats, so this task should bound length and trim rather than enforce a narrow phone-number regex.
- Status validation must align with the existing owner UI statuses to avoid breaking the reservation management workflow.

## Completion Evidence

Codex must provide:

- files changed;
- exact validation rules added;
- tests added/updated;
- focused and full backend test results;
- focused and full frontend test/build results if frontend changed;
- whitespace and JSON validation results;
- implementation commit hash;
- CTO review decision;
- confirmation that the approved task branch was pushed and integrated into `autonomous-integration`;
- confirmation that no merge to `main` or `ai-production-saas-upgrade`, deployment, force-push, destructive operation, or founder-only action occurred.
