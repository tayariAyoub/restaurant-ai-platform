# RestaurantAI Backlog

Backlog priority follows `CTO.md`: broken functionality, security, tenant isolation, data integrity, auth, owner workflows, menu/reservation functionality, customer conversion, reliability, admin usability, performance/mobile/accessibility, SEO, visual polish, then experimental AI.

Current product readiness verdict: `NOT_READY_FOR_PILOT`.

Local founder inspection demo status: `READY`.

## Top Ten Active

1. Define production legal/operator content handoff and approval tracking.
   - Evidence: German Impressum/Datenschutz pages are placeholders and explicitly require operator/legal adaptation before public launch.
   - Value: avoids presenting placeholder legal content as launch-ready.

2. Configure and live-verify a real production S3-compatible upload environment.
   - Evidence: RAI-013 added S3-compatible storage code and mocked tests, but no real bucket, CORS policy, credentials/runtime identity, CDN/public base, backups, lifecycle policy, or live upload verification exists in repository evidence.
   - Value: proves real restaurant media survives production hosting and is browser-accessible.
   - Status: requires founder/operator infrastructure and credentials before autonomous verification can run.

3. Create and run a real pilot environment preflight after founder/operator inputs exist.
   - Evidence: RAI-018 found no critical/high autonomous technical blocker, but hosted pilot readiness still needs real secrets, HTTPS, SMTP, admin credentials, database migration, S3/CDN, backup, rollback, and support-plan verification.
   - Value: converts current repository readiness into a real go/no-go decision for a specific pilot environment.
   - Status: requires founder/operator environment values and infrastructure.

4. Reduce visible lint warning backlog with targeted component tasks.
   - Evidence: RAI-011 restored lint with `0 errors` and `71 warnings`, mostly image optimization, unused variables, set-state-in-effect, and exhaustive-deps.
   - Value: improves frontend maintainability without broad formatting churn.

5. Improve admin dashboard actionability for first restaurant pilots.
   - Evidence: admin pages and analytics overview exist, but owners still need clearer first-run guidance and operational next steps.
   - Value: helps owners understand what to do next.

6. Perform a German copy, encoding, mobile, and accessibility polish pass.
   - Evidence: RAI-010 identified minor copy/encoding polish and no dedicated automated accessibility workflow.
   - Value: improves professionalism after release blockers are closed.

7. Add a first-pilot backup, restore, and migration rehearsal checklist.
   - Evidence: `docs/PRODUCTION_READINESS.md` documents backups and migrations, but RAI-010 still found no practiced backup/restore drill or production runbook evidence.
   - Value: reduces operational risk before any real restaurant data is accepted.

8. Expand browser E2E from smoke to live full-stack pilot checks after environment setup.
   - Evidence: RAI-014 added mocked Chromium smoke coverage, but no live backend/browser E2E against production-like services exists.
   - Value: catches integration failures that mocks cannot cover once a pilot environment exists.
   - Status: depends on a configured pilot environment.

9. Add persisted notification delivery audit history.
   - Evidence: RAI-015 added a manual dashboard test email action, but successful/failed production notification attempts are still only visible through logs.
   - Value: helps operators and support debug missed alerts after a pilot environment exists.

10. Move rate limiting to a shared store before scaled production traffic.
   - Evidence: RAI-010 identified in-memory per-process rate limiting.
   - Value: makes abuse protection consistent under multi-process or multi-instance deployments.

## Completed

- RAI-001: Make the Wise & Ayo premium reservation form submit through the real public reservation API.
  - Completed on branch `autonomous/rai-001-wise-ayo-reservations`.
  - Evidence: `WiseAyoTheme.tsx` now submits to `/restaurants/${restaurant.slug}/reservations`; `WiseAyoTheme.test.tsx` covers success, API failure, and disabled reservations.
- RAI-002: Support HttpOnly cookie admin sessions in the frontend.
  - Completed on branch `autonomous/rai-002-cookie-admin-sessions`.
  - Evidence: `NEXT_PUBLIC_AUTH_COOKIE_ENABLED` controls frontend cookie-session behavior; tests cover login storage, admin shell gating, logout, and `adminRequest` credentials/header behavior.
- RAI-003: Close admin tenant-isolation coverage gaps for media and document mutations.
  - Completed on branch `autonomous/rai-003-tenant-media-isolation`.
  - Evidence: `test_tenant_safety.py` now covers image upload, nested image delete, loading-video upload/delete, and document upload/listing tenant boundaries.
- RAI-004: Make startup database mutation explicitly local-only and directly tested.
  - Completed on branch `autonomous/rai-004-alembic-startup-safety`.
  - Evidence: `AUTO_MIGRATE_ON_STARTUP` now defaults to disabled when unset; backend tests prove production and disabled startup paths do not call schema creation or the legacy bridge.
- RAI-005: Block production startup when upload storage is local-only.
  - Completed on branch `autonomous/rai-005-production-storage-blocker`.
  - Evidence: production config now rejects `STORAGE_PROVIDER=local`; local/demo storage remains allowed outside production and storage tests still pass.
- RAI-006: Show owner-visible email notification health on the admin dashboard.
  - Completed on branch `autonomous/rai-006-notification-health-dashboard`.
  - Evidence: `/admin/dashboard` now includes non-secret notification health; owner and super-admin dashboards show configured/missing email alert state with tests.
- RAI-007: Strengthen reservation/contact validation and reservation status integrity.
  - Completed on branch `autonomous/rai-007-reservation-contact-validation`.
  - Evidence: `ContactCreate` now trims/bounds public reservation/contact payloads, rejects clearly past machine-readable requested times, preserves natural-language requested times, and reservation statuses are limited to the owner UI's supported values with tests.
- RAI-008: Add CSRF origin protection for cookie-auth admin mutations.
  - Completed on branch `autonomous/rai-008-cookie-admin-csrf`.
  - Evidence: unsafe cookie-auth admin mutations now require a trusted frontend `Origin` or fallback `Referer`, while safe methods, bearer calls, and public routes remain unblocked with tests.
- RAI-009: Add critical backend smoke coverage for first-demo customer and owner flows.
  - Completed on branch `autonomous/rai-009-demo-smoke-coverage`.
  - Evidence: `test_demo_smoke.py` now walks owner login, `/auth/me`, public restaurant details, public reservation creation, public pickup order creation, public order tracking, and owner dashboard/orders/reservations visibility through mounted API routers.
- RAI-010: Complete integrated release-readiness audit for a controlled first restaurant pilot.
  - Completed on branch `autonomous/rai-010-release-readiness-audit`.
  - Evidence: `ai-cto/RELEASE_READINESS_AUDIT.md` records the final verdict `NOT_READY_FOR_PILOT`; production mock fallback now requires explicit opt-in; TypeScript validation and README local-demo startup instructions were corrected.
- RAI-011: Restore a real frontend lint quality gate.
  - Completed on branch `autonomous/rai-011-frontend-lint-gate`.
  - Evidence: `pnpm.cmd lint` now runs `eslint .` and passes with `0 errors`; CI runs the repaired lint gate before frontend tests/build.
- RAI-012: Verify the documented Docker demo startup path.
  - Completed on branch `autonomous/rai-012-docker-demo-startup-smoke`.
  - Evidence: isolated Compose project `restaurantai-rai012-smoke` built and started backend, frontend, and database; `/health/ready` returned `ok` at Alembic revision `20260629_0002`; Bella Napoli public API/page and demo admin login worked; throwaway volumes were removed while default volumes remained untouched.
- RAI-013: Add S3-compatible durable upload storage behind production-safe configuration.
  - Completed on branch `autonomous/rai-013-s3-upload-storage`.
  - Evidence: `STORAGE_PROVIDER=s3` now writes validated uploads to S3-compatible object storage with scoped keys and public URLs; production still rejects local storage; S3 config validation and mocked provider tests pass; backend Docker image builds with `boto3==1.43.56`.
- RAI-014: Add browser E2E smoke coverage for critical public and admin UI paths.
  - Completed on branch `autonomous/rai-014-browser-e2e-smoke`.
  - Evidence: `pnpm.cmd e2e` runs Playwright Chromium against a production standalone Next server; 6 smoke tests cover Bella Napoli public/menu routes, legal routes, mobile quick actions, admin login rendering/error handling, and mocked dashboard empty state; CI runs the smoke after frontend build.
- RAI-015: Add an owner-visible notification test email action.
  - Completed on branch `autonomous/rai-015-notification-test-email`.
  - Evidence: `POST /admin/notifications/test-email` returns safe `sent`, `missing_config`, or `send_failed` statuses; dashboard notification health now includes a test-email action; backend and frontend tests cover missing config, successful send, send failure, and dashboard UI behavior.
- RAI-016: Add dialect-aware Alembic drift verification for pgvector.
  - Completed on branch `autonomous/rai-016-pgvector-migration-drift`.
  - Evidence: Alembic type comparison now suppresses only the intentional non-PostgreSQL `knowledge_chunks.embedding` pgvector fallback mismatch; `tests/test_alembic_migrations.py` runs `command.check` after a fresh SQLite upgrade and passes.
- RAI-017: Add a production Content Security Policy for the Next.js frontend.
  - Completed on branch `autonomous/rai-017-production-csp`.
  - Evidence: production Next.js responses now include a CSP header; CSP source construction is unit-tested; Playwright verifies public/admin pages run under CSP without console violations; configured extra sources must be explicit HTTPS origins and cannot use wildcards or production `unsafe-eval`.
- RAI-018: Perform an integrated pilot readiness re-audit after production CSP.
  - Completed on branch `autonomous/rai-018-pilot-readiness-reaudit`.
  - Evidence: `ai-cto/RELEASE_READINESS_AUDIT.md` now records the current verdict: founder-led local/private demo is `READY_WITH_PRECHECKS`, controlled hosted private pilot remains `NOT_READY`, broader public production launch remains `NOT_READY`, and no critical/high autonomous technical blocker justifies automatic RAI-019.
- RAI-019: Prepare a complete local founder-inspection demo.
  - Completed on branch `autonomous/rai-019-founder-inspection-demo`.
  - Evidence: `docs/FOUNDER_INSPECTION_GUIDE.md` documents exact local Docker commands, URLs, credentials, persona checklists, stop/reset commands, and honest limitations; isolated Docker smoke verified Bella Napoli customer reservation/contact/order/tracking, owner visibility and tenant restriction, platform-admin visibility, notification missing-config behavior, and browser logout.

## Later

- Expand AI setup quality scoring and unanswered-question workflows.
