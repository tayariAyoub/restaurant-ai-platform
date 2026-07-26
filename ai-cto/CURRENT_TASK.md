# Current CTO Task

## Task ID

`RAI-001`

## Title

Submit Wise & Ayo reservations through the real public API.

## State

`APPROVED`

Implementation commit: `c4ca510` - `Wire Wise Ayo reservations to API`.

CTO decision: `APPROVED`.

## Problem

The premium Wise & Ayo public demo includes a polished reservation form, but the current theme handles submission locally and only shows a simulated success message. That means a restaurant owner would not receive the request in the admin reservation workflow and the backend notification system would not run.

This is a broken customer conversion flow on the newest premium demo. It directly affects first-demo trust because a visitor can believe they booked while the restaurant receives nothing.

## Repository Evidence

- `frontend/components/public/restaurant/WiseAyoTheme.tsx` defines `handleReservation`, prevents default submission, shows a local thank-you message, and does not call `request`.
- `frontend/components/RestaurantSite.tsx` already submits the standard reservation page to `/restaurants/${restaurant.slug}/reservations`.
- `backend/app/api/public.py` exposes `POST /restaurants/{slug}/reservations`, checks `restaurant.reservations_enabled`, creates `ContactRequest`, commits it, and calls `notify_new_contact_request`.
- `backend/app/schemas.py` defines `ContactCreate` with `name`, `email`, `phone`, `party_size`, `requested_at`, and `message`.
- `backend/app/services/notifications.py` sends or safely skips reservation email notifications.
- `frontend/lib/mockRestaurants.ts` marks Wise & Ayo as `reservations_enabled: true`.
- Backlog item 2 identifies this exact issue.

## Affected Users

- Restaurant visitors using the Wise & Ayo premium public demo.
- Restaurant owners expecting reservation/contact requests to appear in the admin dashboard.
- Ayoub during first sales demos, because a fake reservation success state undermines trust.

## Business Value

This task converts a premium-looking demo interaction into a real platform workflow. It improves sellability more than additional visual polish because it proves the public site, backend, admin reservations, and notification pipeline are connected.

## Exact Scope

Implement API-backed reservation submission for `WiseAyoTheme.tsx` only.

Required behavior:

- Submit the Wise & Ayo reservation form to `/restaurants/${restaurant.slug}/reservations`.
- Preserve the existing visual design and layout.
- Include the required backend payload fields:
  - `name`
  - `email`
  - `phone`
  - `party_size`
  - `requested_at`
  - `message`
- Add customer email and phone fields if the current form does not collect them.
- Build `requested_at` from the selected date and time.
- Include seating preference and special requests in `message`.
- Show an in-theme pending state while submitting.
- Show a real success message only after the API succeeds.
- Show a clear error message if the API fails.
- Disable submission while already submitting.
- Respect `restaurant.reservations_enabled === false` by disabling/gating the form and not posting.
- Keep the newsletter as local/non-product behavior unless a real API already exists.

Likely files:

- `frontend/components/public/restaurant/WiseAyoTheme.tsx`
- `frontend/app/restaurants/[slug]/page.test.tsx` or another existing frontend test file suitable for this theme.
- `frontend/test/fixtures.ts` or `frontend/lib/mockRestaurants.ts` only if test data needs a narrow adjustment.
- `ai-cto/IMPLEMENTATION_REPORT.md`
- `ai-cto/RUN_STATE.json`

## Acceptance Criteria

- A valid Wise & Ayo reservation posts to `/restaurants/wise-and-ayo/reservations`.
- The payload has the backend-compatible shape and includes date/time, party size, seating preference, special requests, email, and phone.
- The form resets after a successful API response.
- A failed API request leaves the form usable and displays the error.
- Disabled reservations do not call the API and communicate that reservations are unavailable.
- Existing standard RestaurantSite reservation behavior is unchanged.
- No backend contract, schema, route, migration, admin route, pricing, legal page, or deployment behavior is changed.

## Tests Required

Frontend tests must cover:

- successful Wise & Ayo reservation submission calls the public reservation endpoint with the expected payload;
- failed reservation submission displays an error and does not fake success;
- disabled Wise & Ayo reservations do not submit to the API.

Run:

```powershell
cd frontend
pnpm.cmd test
pnpm.cmd build
```

Backend tests are optional only if no backend files change. If backend files are changed, run:

```powershell
cd backend
python -m pytest
```

## Prohibited Unrelated Changes

- Do not redesign the Wise & Ayo theme.
- Do not change ordering behavior.
- Do not change admin dashboard behavior.
- Do not change backend schemas or route paths unless a test proves it is absolutely necessary.
- Do not add payments, SMS, calendar integrations, notification centers, or CRM features.
- Do not touch legal documents.
- Do not migrate auth storage in this task.
- Do not modify pricing, billing, domains, DNS, production deployment, or secrets.

## Risks

- Adding fields may disturb the original form spacing on mobile.
- Payload mismatch could break backend reservation creation.
- Tests may need to mock the shared `request` helper carefully because the theme is a client component.

## Completion Evidence

Codex must provide:

- files changed;
- implementation summary;
- exact request payload evidence from tests;
- validation command results;
- final git status;
- implementation commit hash;
- note that no merge or deployment occurred.
