# Architecture And Product Decisions

## 2026-07-26 - Establish Autonomous CTO System

Decision: Create an `ai-cto` operating system and `AGENTS.md` so future Codex sessions follow the CTO/Codex/founder workflow.

Reasoning:

- RestaurantAI now has enough frontend, backend, admin, public-site, and production-hardening surface area that autonomous work needs strict scope control.
- Codex must not approve its own implementation.
- Founder approval boundaries must be explicit for merge, deployment, billing, legal, customer communication, destructive data operations, and business-model changes.

Consequences:

- Initial run state is `NEEDS_CTO_PLAN`.
- No first product task is implemented in this setup commit.
- Future engineering must start from `CURRENT_TASK.md` and end with `IMPLEMENTATION_REPORT.md` plus independent CTO review.

## 2026-07-26 - Connect Premium Demo Reservations To Real API

Decision: Approve RAI-001 on `autonomous/rai-001-wise-ayo-reservations`.

Reasoning:

- Wise & Ayo is the current premium demo theme and its reservation form previously produced a local fake success state.
- The backend already has a public reservation API, admin reservation records, service-setting enforcement, and email notification hooks.
- Connecting the themed form to the existing API improves first-demo trust and restaurant-owner value without changing backend contracts.

Consequences:

- Wise & Ayo reservations now submit to `/restaurants/${restaurant.slug}/reservations`.
- The form collects email and optional phone because the backend reservation schema requires email and operators need contact details.
- Seating preference and special requests are preserved in the existing `message` field.
- Broader reservation modeling, availability, and guest confirmation remain future backlog items.

## 2026-07-26 - Enable Frontend Cookie Admin Sessions

Decision: Approve RAI-002 on `autonomous/rai-002-cookie-admin-sessions`.

Reasoning:

- The backend already supported HttpOnly cookie auth, but the frontend still forced browser-readable localStorage bearer tokens.
- Production admin sessions should be able to avoid JavaScript-persisted bearer tokens without removing bearer compatibility for local development.
- The safest scoped change was to make shared frontend auth/API helpers cookie-aware instead of editing every admin page.

Consequences:

- `NEXT_PUBLIC_AUTH_COOKIE_ENABLED=true` now makes login suppress local token storage and lets `AdminShell` validate sessions through `/auth/me`.
- Admin requests include browser credentials and omit an empty bearer header when no token exists.
- Docker and docs now pair backend `AUTH_COOKIE_ENABLED` with frontend `NEXT_PUBLIC_AUTH_COOKIE_ENABLED`.
- Explicit CSRF-token/origin-check hardening remains a future security backlog item for cookie-auth admin mutations.

## 2026-07-26 - Add Tenant-Isolation Evidence For Media Routes

Decision: Approve RAI-003 on `autonomous/rai-003-tenant-media-isolation`.

Reasoning:

- Tenant isolation is a first-sale security requirement for a multi-tenant restaurant platform.
- Existing tests already covered many admin routes, but media/document mutation edges needed stronger consolidated evidence.
- The safest useful change was to add route-level and nested-resource regression tests without changing product code when no leak was found.

Consequences:

- `backend/tests/test_tenant_safety.py` now covers image upload, nested image delete, loading video upload/delete, and document upload/list tenant boundaries.
- Forbidden route-level paths assert downstream media/document services are not called.
- No runtime behavior changed because existing route and service checks passed the new tests.
- Future admin mutation endpoints must continue adding tenant-specific allowed and forbidden tests.

## 2026-07-26 - Make Startup Schema Mutation Explicit Local Opt-In

Decision: Approve RAI-004 on `autonomous/rai-004-alembic-startup-safety`.

Reasoning:

- Production schema changes must be Alembic-managed and intentional, not a side effect of application boot.
- The old startup compatibility path is still useful for local demos, but it should require explicit `AUTO_MIGRATE_ON_STARTUP=true`.
- Direct startup tests are valuable because helper-level tests alone do not prove `prepare_database_for_startup()` avoids schema mutation in disabled or production-like modes.

Consequences:

- `AUTO_MIGRATE_ON_STARTUP` now defaults to disabled when unset.
- Production remains blocked from legacy startup schema mutation even if the flag is true.
- Docker Compose fallbacks no longer enable demo seeding or legacy startup mutation when no `.env` exists; `.env.example` remains the intentional local demo opt-in path.
- Alembic remains the production migration path; backup/restore drills and production migration runbook practice remain future work.

## 2026-07-26 - Establish Autonomous Integration Branch

Decision: Create `autonomous-integration` from the latest approved RAI-004 commit and make it the permanent base branch for autonomous development.

Reasoning:

- The approved RAI-001 through RAI-004 task branches are stacked historically, which preserves useful evidence but is not a safe long-term branch strategy.
- Future autonomous tasks need a stable integration base so each task branch starts from the latest approved autonomous state instead of from the previous task branch.
- Integrating approved task branches into `autonomous-integration` allows continuous autonomous progress without authorizing merges into `main` or `ai-production-saas-upgrade`.

Consequences:

- Existing approved branches remain preserved and must not be rewritten, rebased, force-pushed, deleted, or recreated.
- Future task branches must start from the latest approved commit on `autonomous-integration`.
- Future task branches must use `autonomous/<task-id>-<short-name>`.
- Creating a new task branch from the previous task branch is prohibited.
- After CTO approval and successful validation, Codex may integrate the approved task branch into `autonomous-integration` using a normal fast-forward or non-force merge.
- Tasks with CTO status `REJECTED`, `BLOCKED`, or `READY_FOR_REVIEW` must not be integrated.
- Integration into `autonomous-integration` does not authorize merging into `main`, merging into `ai-production-saas-upgrade`, deployment, or any founder-only action.

## 2026-07-26 - Block Production Local Upload Storage

Decision: Approve RAI-005 on `autonomous/rai-005-production-storage-blocker`.

Reasoning:

- Restaurant images, loading videos, and AI knowledge documents are product data.
- The codebase currently implements only local filesystem upload storage and serves it from `/uploads`.
- Local filesystem upload storage is acceptable for local demos but unsafe for production container replacement, redeployments, or multi-instance hosting.
- Since no real durable provider exists yet, production should fail loudly instead of pretending local uploads are safe.

Consequences:

- `APP_ENV=production` with `STORAGE_PROVIDER=local` is now a configuration error.
- Local/demo environments can still use `STORAGE_PROVIDER=local`.
- Unsupported storage providers remain rejected until implemented.
- Production upload readiness now requires a future durable storage provider task before real hosted upload use.

## 2026-07-26 - Surface Notification Health In The Dashboard

Decision: Approve RAI-006 on `autonomous/rai-006-notification-health-dashboard`.

Reasoning:

- Public order and reservation/contact requests are saved even when SMTP is missing, but owners need to know whether email alerts are active.
- Backend logs are not enough for restaurant operations; missed orders and table requests are first-pilot trust failures.
- The safest scoped improvement is a non-secret dashboard health signal derived from existing notification config.

Consequences:

- `/admin/dashboard` now includes `notification_health`.
- Owner and super-admin dashboards show configured or missing email alert state.
- Only safe missing environment variable names are shown; SMTP values and secrets are not exposed.
- Notification sending behavior is unchanged.
- Live SMTP deliverability checks, delivery audit history, and test-email actions remain future work.

## 2026-07-26 - Harden Reservation Contact Validation

Decision: Approve RAI-007 on `autonomous/rai-007-reservation-contact-validation`.

Reasoning:

- Reservation/contact requests are a core customer conversion path, and bad request data directly affects restaurant-owner trust.
- The existing database stores `requested_at` as a string, so the safest production-hardening slice is validation and normalization without a migration.
- Admin reservation status should be constrained to the statuses the owner UI actually understands.

Consequences:

- Public reservation/contact create payloads are trimmed and bounded before storage.
- Clearly past machine-readable requested times are rejected, while natural-language values such as `Friday 19:00` remain accepted until a future structured date/time migration.
- Reservation status updates are limited to `new`, `confirmed`, `declined`, and `completed`, and accepted values are stored lowercase.
- `ContactOut` is separate from `ContactCreate` so historical stored reservations can still serialize.
- This does not add availability, table inventory, duplicate detection, guest confirmation, calendar integrations, database schema changes, or migrations.

## 2026-07-26 - Add Cookie Admin CSRF Origin Protection

Decision: Approve RAI-008 on `autonomous/rai-008-cookie-admin-csrf`.

Reasoning:

- HttpOnly admin cookies improve token storage safety but require CSRF-specific protection for browser-attached credentials.
- The repository already validates frontend origins for CORS, making an Origin/Referer check the smallest safe hardening step.
- The guard should protect cookie-auth admin mutations without changing public routes or bearer-token API compatibility.

Consequences:

- Unsafe cookie-auth admin mutations under `/api/admin` now require a trusted frontend `Origin` or fallback `Referer`.
- Missing, `null`, malformed, or untrusted origins/referers are rejected with `403`.
- Safe admin reads, public customer routes, bearer-token requests, and disabled cookie-auth mode remain unblocked by this middleware.
- This is an origin/referer guard, not a full CSRF token system.
- Deployments must preserve `Origin` or `Referer` headers for cookie-auth admin mutations.

## 2026-07-26 - Add First-Demo Backend Smoke Coverage

Decision: Approve RAI-009 on `autonomous/rai-009-demo-smoke-coverage`.

Reasoning:

- RestaurantAI needs confidence that the first-demo path works across customer and owner APIs, not only in isolated unit tests.
- The repository does not currently include Playwright, Cypress, or a browser E2E script, so route-level FastAPI smoke coverage is the safest immediate hardening slice.
- The test should prove real mounted routers work together without changing runtime behavior or adding dependencies.

Consequences:

- `backend/tests/test_demo_smoke.py` now covers owner login, `/auth/me`, public restaurant details, public reservation creation, public pickup order creation, public order tracking, owner dashboard stats, owner restaurant overview, owner orders, and owner reservations.
- Notifications are mocked in the smoke test so CI does not depend on SMTP.
- This is backend route-level smoke coverage, not browser E2E coverage.
- Future browser E2E remains a separate backlog task.

## 2026-07-26 - Complete Release-Readiness Audit With Negative Pilot Verdict

Decision: Approve RAI-010 on `autonomous/rai-010-release-readiness-audit` as a completed audit and set the product readiness verdict to `NOT_READY_FOR_PILOT`.

Reasoning:

- The audit produced repository-backed evidence across backend, frontend, migrations, Docker configuration, security, legal/operator state, customer flows, owner flows, and validation gates.
- Backend pytest, frontend tests, TypeScript, and production build pass.
- The configured frontend lint gate fails because `frontend/package.json` uses `next lint` with the installed Next.js 16 setup.
- Production mock restaurant fallback was too permissive and is now explicit opt-in through `NEXT_PUBLIC_DEMO_FALLBACK=true`.
- Production upload storage remains intentionally blocked because only local storage exists.
- Impressum/Datenschutz pages remain placeholders and require founder/operator/legal approval before public use.
- Docker demo instructions were corrected, but live isolated startup verification remains a next task.

Consequences:

- RAI-010 is approved as an honest audit; this does not mean RestaurantAI is approved for pilot.
- The next autonomous task should prioritize the broken frontend lint gate unless a higher-severity blocker appears.
- The active backlog now starts with lint, Docker startup smoke, durable upload storage, legal handoff, browser E2E, and notification deliverability.
- No merge to `main`, merge to `ai-production-saas-upgrade`, deployment, force-push, legal content change, customer communication, or destructive database operation is authorized by this decision.

## 2026-07-26 - Restore Frontend Lint Gate For Next.js 16

Decision: Approve RAI-011 on `autonomous/rai-011-frontend-lint-gate`.

Reasoning:

- RAI-010's highest safe blocker was that `pnpm.cmd lint` failed before source analysis because the project still used `next lint`.
- The frontend is on Next.js 16.2.9, so the maintainable path is direct ESLint execution with flat config.
- RAI-011 adds `eslint@9.39.5` and `eslint-config-next@16.2.9`, replaces the lint script with `eslint .`, and adds a CI lint step before frontend tests/build.
- Lint source coverage remains meaningful for `app`, `components`, `lib`, tests, and config files.
- Ignored paths are limited to generated/build/cache artifacts.
- Blocking lint errors were fixed without broad refactors or mass suppressions.
- `react-hooks/set-state-in-effect` remains visible as a warning because making it a hard error during first lint adoption would force broad UI data-flow refactors outside RAI-011.

Consequences:

- The broken frontend lint gate is closed.
- CI will now fail on ESLint errors.
- Remaining lint warnings become visible backlog, not hidden release blockers.
- The product remains `NOT_READY_FOR_PILOT` because Docker startup verification, durable storage, and legal/operator handoff remain open.
- The next autonomous task should prioritize isolated Docker demo startup verification.

## 2026-07-26 - Verify Local Docker Demo Startup

Decision: Approve RAI-012 on `autonomous/rai-012-docker-demo-startup-smoke`.

Reasoning:

- A first restaurant-owner demo needs a repeatable way to start the local product, seed demo data, serve the public restaurant website, and sign into admin.
- The documented Docker path had been corrected in RAI-010 but not live-verified.
- The isolated smoke used a unique Compose project name, verified `.env.example` demo flags, built and started backend/frontend/database containers, checked health/readiness, public restaurant API, frontend route, admin login, and cleaned up throwaway volumes.
- The first smoke exposed that local startup schema creation did not create/stamp `alembic_version`, so `/health/ready` returned a warning even though the local demo was usable.
- The narrow accepted fix stamps the Alembic head only after the explicit non-production legacy startup schema bridge succeeds.

Consequences:

- The Docker demo startup blocker is closed.
- Local/demo startup readiness now reports Alembic revision `20260629_0002` after the explicit startup schema bridge prepares the database.
- Production remains blocked from automatic startup schema mutation and stamping by existing config validation and `should_run_legacy_startup_migrations`.
- The product remains `NOT_READY_FOR_PILOT` because durable production upload storage and real operator/legal readiness remain unresolved.
- The next highest safe blocker is durable upload storage or a founder-approved formal scope-out before hosted pilot use.

## 2026-07-26 - Add S3-Compatible Upload Storage Provider

Decision: Approve RAI-013 on `autonomous/rai-013-s3-upload-storage`.

Reasoning:

- Production rejected local upload storage correctly, but no durable provider existed.
- Restaurant images, loading videos, and AI knowledge documents are product data and must survive container replacement, redeployments, and multi-instance hosting.
- The safest useful implementation is provider-level S3-compatible storage because existing upload consumers already call `get_storage_service()`.
- The implementation preserves local demo storage, keeps production rejecting `local`, accepts `s3` only with required settings, and requires `S3_PUBLIC_BASE_URL` in production for browser-usable asset URLs.
- Tests use a fake S3 client and do not contact paid or external infrastructure.

Consequences:

- `STORAGE_PROVIDER=s3` is now a supported backend storage mode.
- `boto3==1.43.56` is pinned in backend requirements and the backend Docker image builds with it.
- S3 object keys are scoped by upload prefix, restaurant ID, optional folder, and safe filename.
- S3 deletes are limited to URLs generated under the configured public base URL and key prefix.
- Real production readiness still requires founder/operator bucket setup, CORS, credentials/runtime identity, public base/CDN, backups, lifecycle rules, and live upload verification.
- The product remains `NOT_READY_FOR_PILOT`.
- The next safe autonomous coding blocker is browser E2E smoke coverage for critical public and admin UI paths.

## 2026-07-26 - Add Browser E2E Smoke Coverage

Decision: Approve RAI-014 on `autonomous/rai-014-browser-e2e-smoke`.

Reasoning:

- RAI-010 found no browser E2E gate for the public restaurant and admin login experience.
- Backend smoke tests and component tests do not prove production browser routing, hydration, standalone asset serving, or responsive customer UI behavior.
- Playwright Chromium smoke coverage gives deterministic browser evidence without requiring real backend credentials or paid infrastructure.
- The smoke runs against a production standalone Next.js server with explicit demo fallback and mocked admin API responses only where the test is intentionally frontend-scoped.
- CI now runs the browser smoke after frontend build.

Consequences:

- `pnpm e2e` is now a frontend quality gate.
- CI installs Playwright Chromium and runs the browser smoke.
- Vitest remains scoped to `*.test.ts` and `*.test.tsx` so Playwright specs are not collected by the unit-test runner.
- Live full-stack browser E2E against a production-like backend remains future work after a pilot environment exists.
- The product remains `NOT_READY_FOR_PILOT` because real S3 environment verification and legal/operator readiness still require founder/operator inputs.
- The next safe autonomous task should target owner notification verification or targeted lint warning reduction unless Ayoub provides the infrastructure or legal inputs for higher-priority blockers.

## 2026-07-26 - Add Owner-Visible Notification Test Email

Decision: Approve RAI-015 on `autonomous/rai-015-notification-test-email`.

Reasoning:

- RAI-006 made SMTP notification health visible, but owners still could not verify that configured alerts reach the inbox.
- Missing an order or reservation is a high-trust first-pilot failure.
- A manual test-email action closes the highest-value part of the notification verification gap without adding schema, queues, SMS, or a broad notification center.
- The endpoint is protected by existing admin authentication and returns only safe status/missing-config information.
- Customer order and reservation/contact requests remain successful even when normal notification delivery is missing or fails.

Consequences:

- Owners and admins can send a test email from the dashboard notification health panel when SMTP alerts are configured.
- Missing config and SMTP failures are shown with safe generic UI messages.
- Persisted notification delivery audit history remains a later reliability task.
- Product readiness remains `NOT_READY_FOR_PILOT` because legal/operator approval and real S3/infrastructure verification still require founder/operator inputs.
- The next safe autonomous blocker should be PostgreSQL-aware migration drift verification unless Ayoub provides legal/S3 inputs.

## 2026-07-26 - Add Pgvector-Aware Migration Drift Check

Decision: Approve RAI-016 on `autonomous/rai-016-pgvector-migration-drift`.

Reasoning:

- RAI-010 found SQLite `alembic check` noise for `knowledge_chunks.embedding` because PostgreSQL uses pgvector `Vector(1536)` while SQLite migration tests intentionally use JSON.
- Alembic type comparison should remain enabled because broad suppression would hide real schema drift.
- A narrow comparator for only the non-PostgreSQL pgvector fallback preserves useful type checking while closing the known false positive.
- Adding `command.check(config)` after a fresh SQLite upgrade turns drift verification into an automated regression test.

Consequences:

- Local migration drift checks are more trustworthy.
- PostgreSQL and non-embedding columns still use normal Alembic type comparison.
- No model, schema, or migration revision changed.
- Real PostgreSQL-backed drift verification and migration rehearsal remain future work when pilot infrastructure exists.
- Product readiness remains `NOT_READY_FOR_PILOT` because legal/operator approval and real S3/infrastructure verification still require founder/operator inputs.
- The next safe autonomous blocker should be strict production CSP unless Ayoub provides legal/S3 inputs.

## 2026-07-26 - Add Production Frontend Content Security Policy

Decision: Approve RAI-017 on `autonomous/rai-017-production-csp`.

Reasoning:

- RAI-010 identified missing strict browser CSP as a remaining production-launch hardening gap.
- The Next.js frontend now sets a production `Content-Security-Policy` header through `next.config.ts`.
- CSP construction is isolated in `frontend/lib/csp.ts` and covered by unit tests.
- The policy avoids wildcard sources and production `unsafe-eval`.
- Configured extra source variables accept only explicit HTTPS origins and reject wildcards, HTTP origins, invalid origins, `unsafe-eval`, and configured inline allowances.
- Playwright verifies public and admin pages receive the CSP header and run without CSP console violations in the production standalone smoke.

Consequences:

- Browser-side production hardening is materially better before public restaurant traffic.
- Current demo image and Wise & Ayo Google Fonts origins are explicitly allowed.
- S3/CDN image and media origins must be configured through `CSP_IMAGE_SRC` and `CSP_MEDIA_SRC` before real production uploads are browser-rendered from an external asset host.
- `unsafe-inline` remains for scripts and styles because the current Next.js/static output, JSON-LD scripts, React style attributes, and theme style tags rely on inline execution.
- A nonce-based CSP remains a future architecture task, not part of RAI-017.
- Product readiness remains `NOT_READY_FOR_PILOT` because legal/operator approval and real S3/CDN infrastructure verification still require founder/operator inputs and a fresh pilot readiness re-audit.
- The next autonomous task should be RAI-018, an integrated pilot readiness re-audit.

## 2026-07-26 - Re-Audit Pilot Readiness After Production CSP

Decision: Approve RAI-018 on `autonomous/rai-018-pilot-readiness-reaudit`.

Reasoning:

- The RAI-010 release audit was stale after RAI-011 through RAI-017 closed several old blockers.
- Current local validation passed across backend, frontend lint, frontend tests, TypeScript, frontend build, Playwright browser smoke, Docker Compose config, and CTO JSON/diff checks.
- The updated audit gives a more precise verdict:
  - founder-led local/private demo is `READY_WITH_PRECHECKS`;
  - controlled hosted private pilot with one real restaurant is `NOT_READY`;
  - broader public production launch is `NOT_READY`.
- The audit found no critical/high autonomous technical blocker after RAI-017.
- The highest remaining blockers require founder/operator legal, infrastructure, credential, production environment, or business inputs.

Consequences:

- Do not start RAI-019 automatically.
- Automatic coding should pause until Ayoub provides founder/operator inputs or explicitly selects another autonomous task.
- The next useful work after founder inputs is likely real legal/operator handoff, real S3/CDN verification, or real pilot environment preflight.
- No merge into `main`, merge into `ai-production-saas-upgrade`, deployment, legal fact change, customer communication, or destructive operation is authorized.

## 2026-07-26 - Prepare Founder Inspection Demo

Decision: Approve RAI-019 on `autonomous/rai-019-founder-inspection-demo`.

Reasoning:

- Ayoub explicitly asked to prepare RestaurantAI for a local founder-inspection demo after RAI-018 found founder-led local/private demo readiness with prechecks.
- The highest-value work was not another feature, but an exact, honest guide plus live verification of the current three-persona product surface.
- `docs/FOUNDER_INSPECTION_GUIDE.md` gives copyable local Docker commands, exact URLs, local-only credentials, customer/owner/platform-admin inspection checklists, stop/reset commands, and clear implemented/partial/missing notes.
- Live isolated Docker validation proved the existing seeded demo can run locally and support customer reservation/contact/order/tracking, owner visibility, tenant restriction, platform-admin visibility, notification missing-config behavior, and browser logout.
- No product code, schema, auth, legal facts, production credentials, deployment, protected branch, or customer communication changed.

Consequences:

- Founder-led local inspection is `READY`.
- The product remains `NOT_READY_FOR_PILOT` for hosted real-restaurant traffic because legal/operator content, real S3/CDN, SMTP deliverability, production environment preflight, backups, monitoring, and support operations remain unresolved.
- The restaurant-specific contact page is contact details only; the current working customer request form is the global `/contact` route.
- Do not start RAI-020 automatically.
- No merge into `main`, merge into `ai-production-saas-upgrade`, deployment, legal fact change, customer communication, or destructive operation is authorized.
