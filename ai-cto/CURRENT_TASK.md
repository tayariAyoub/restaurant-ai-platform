# Current CTO Task

## Task ID

`RAI-003`

## Title

Close admin tenant-isolation coverage gaps for media and document mutations.

## State

`APPROVED`

Implementation commit: `9a468a8` - `Add tenant isolation tests for media routes`.

CTO decision: `APPROVED`.

## Problem

RestaurantAI is multi-tenant. The backend has many admin endpoints that mutate restaurant-owned data, and tenant isolation must be proven before serious pilots. Existing tests cover many restaurant, menu, order, reservation, FAQ, driver, AI, image, loading-video, and document paths, but the consolidated tenant-safety evidence has gaps around media/document mutation edges.

The highest-value safe next step is to complete a route-by-route audit for admin mutation endpoints and add missing regression tests for tenant-owned media/document operations. If tests expose an actual gap, fix only that gap.

## Repository Evidence

- `backend/app/api/admin.py` exposes tenant-owned admin mutation routes for restaurants, categories, menu items, images, image URLs, loading videos, documents, FAQs, unanswered messages, AI tests, reservations, orders, drivers, driver assignment, and delivery status.
- Most tenant-owned routes call `restaurant_service.get_restaurant_for_user` before service work.
- `backend/tests/test_tenant_safety.py` already covers restaurant access, restaurant creation ownership, image URL creation, menu mutations, order updates, drivers/delivery, reservations, public order tracking, public order/reservation settings, AI context, FAQs, unanswered messages, and admin AI test routing.
- Separate route tests exist in `backend/tests/test_admin_images.py`, `backend/tests/test_admin_loading_video.py`, and `backend/tests/test_admin_documents.py`, but consolidated tenant-safety coverage is missing for several media/document edges.
- Inspection found likely missing tenant-safety evidence for:
  - uploaded image creation through `admin.upload_image`;
  - deleting another tenant's existing image through a valid owner route;
  - deleting another tenant's loading video route;
  - listing another tenant's documents;
  - uploading documents through the route function with wrong-tenant access.

## Affected Users

- Restaurant owners whose private media, documents, AI knowledge, orders, and reservation data must not be visible or mutable by another restaurant owner.
- Ayoub during pilots, because tenant isolation is a core trust and legal risk.
- Future developers, because route-level tests prevent accidental regressions in new admin workflows.

## Business Value

This directly strengthens sellability and production readiness. Multi-tenant platforms cannot be responsibly sold if owners might access or mutate another restaurant's assets or knowledge base.

## Exact Scope

Perform an evidence-backed audit of admin mutation tenant isolation and add missing backend tests for media/document tenant-owned routes.

Required behavior:

- Confirm each tenant-owned admin mutation route either:
  - requires super-admin authority where appropriate; or
  - calls `get_restaurant_for_user` before mutating restaurant-owned records; and
  - uses service-level restaurant ID checks for nested resource IDs where applicable.
- Add tests in the existing backend tenant-safety area for missing media/document edges:
  - owner can upload an image for their own restaurant;
  - owner cannot upload an image for another restaurant and the image service is not called;
  - owner cannot delete another tenant's image through their own restaurant route;
  - owner cannot upload or delete loading video for another restaurant and the loading-video service is not called;
  - owner cannot list or upload documents for another restaurant and the document service is not called for forbidden upload;
  - valid owner media/document behavior still works where practical.
- If an actual tenant leak is discovered, fix only that route/service gap and add a failing-then-passing test.
- Keep the audit lightweight; do not introduce a new framework or broad test harness.

Likely files:

- `backend/tests/test_tenant_safety.py`
- `backend/app/api/admin.py` only if a real gap is found
- relevant backend service file only if a real nested-resource gap is found
- `ai-cto/IMPLEMENTATION_REPORT.md`
- `ai-cto/RUN_STATE.json`

## Acceptance Criteria

- A clear audit result exists in the implementation report listing admin mutation endpoints reviewed.
- Backend tests prove forbidden cross-tenant access for image upload, image delete, loading video upload/delete, and document upload/listing.
- Backend tests prove at least one valid owner media or document mutation still succeeds.
- Tests verify forbidden route paths do not call downstream services when route-level authorization should block first.
- Any discovered cross-tenant mutation bug is fixed.
- No frontend behavior, database schema, migration, pricing, legal, deployment, or auth behavior is changed.

## Tests Required

Run focused backend tests:

```powershell
cd backend
python -m pytest tests/test_tenant_safety.py tests/test_admin_images.py tests/test_admin_loading_video.py tests/test_admin_documents.py
```

Run full backend tests:

```powershell
cd backend
python -m pytest
```

Frontend tests/build are optional unless frontend files change. If frontend files change, run:

```powershell
cd frontend
pnpm.cmd test
pnpm.cmd build
```

## Prohibited Unrelated Changes

- Do not redesign frontend/admin UI.
- Do not change auth, cookies, roles, password behavior, CORS, or CSRF handling in this task.
- Do not change public ordering/reservation behavior.
- Do not change database schema or migrations.
- Do not add storage providers.
- Do not add broad abstractions or refactor all admin routes.
- Do not weaken existing tests.
- Do not merge, deploy, change pricing, legal documents, domains, DNS, secrets, or customer communication.

## Risks

- Route functions with async uploads require careful lightweight test doubles.
- Direct route-function tests can bypass FastAPI dependency resolution if written incorrectly; tests must pass explicit owner users and assert downstream service calls are not reached.
- If a real gap is found in file/media deletion, storage side effects must be checked without deleting unrelated local files.

## Completion Evidence

Codex must provide:

- files changed;
- audit matrix of endpoints reviewed;
- tests added/updated;
- any backend rules fixed, if applicable;
- validation command results;
- final git status;
- implementation commit hash;
- note that no merge or deployment occurred.
