# Current Repository State

Last inspected: 2026-07-26.

Branch inspected: `autonomous/rai-019-founder-inspection-demo`.

Latest implementation commit inspected: `ab328db` - `Add founder inspection demo guide`.

Current product readiness verdict: `NOT_READY_FOR_PILOT`.

RAI-019 readiness detail:

- founder-led local/private demo: `READY`;
- controlled hosted private pilot with one real restaurant: `NOT_READY`;
- broader public production launch: `NOT_READY`;
- `docs/FOUNDER_INSPECTION_GUIDE.md` now gives Ayoub exact local demo commands, URLs, credentials, persona checklists, stop/reset commands, and honest implemented/partial/missing notes;
- RAI-019 verified an isolated local Docker demo from `.env.example`, including customer reservation/contact/order/tracking, owner visibility, owner tenant restrictions, platform-admin visibility, notification missing-config behavior, and browser logout;
- hosted pilot readiness still requires founder/operator legal, infrastructure, credential, and production environment inputs.

## Repository Evidence

- The repository contains a Next.js/React frontend, FastAPI backend, Alembic migrations, Docker Compose configuration, and GitHub Actions CI.
- Frontend: Next.js 16, React 19, TypeScript, Tailwind CSS, Vitest, ESLint.
- Backend: FastAPI, SQLAlchemy, PostgreSQL with pgvector, Alembic, pytest.
- `CONTRIBUTING.md` and `docs/GITHUB_WORKFLOW.md` describe `ai-production-saas-upgrade` as the protected working branch.
- Autonomous development uses `autonomous-integration` as the approved-task base branch.

## Public Website Evidence

- Public restaurant routes exist under `frontend/app/restaurants/[slug]/` for home, menu, reservations, gallery, contact, events, and order tracking.
- `docs/FOUNDER_INSPECTION_GUIDE.md` documents Bella Napoli as the primary full-stack local founder demo and Wise & Ayo as the premium theme route.
- `RestaurantWebsiteClient.tsx` loads backend restaurant data and can fall back to local demo restaurants.
- RAI-010 changed production demo fallback so mock restaurant data requires explicit `NEXT_PUBLIC_DEMO_FALLBACK=true`; production no longer silently renders Bella Napoli or Wise & Ayo when backend data is unavailable.
- `RestaurantSite.tsx` renders the standard public restaurant experience and submits reservations through the public API.
- `WiseAyoTheme.tsx` exists as a premium public demo theme for `wise-and-ayo`.
- RAI-001 connects the Wise & Ayo reservation form to `/restaurants/${restaurant.slug}/reservations` and respects disabled reservations.
- RAI-007 adds non-visual public reservation/contact form guardrails and trims reservation/contact payloads before API submission.
- The restaurant-specific Bella Napoli contact route currently presents contact details; the working customer request form is the global `/contact` route backed by `/api/contact`.
- German legal placeholder routes exist at `frontend/app/impressum/page.tsx` and `frontend/app/datenschutz/page.tsx`.

## Admin Dashboard Evidence

- Admin app routes exist for dashboard, restaurants, users, builder, restaurant edit, design, menu, images, chatbot, orders, reservations, and customers.
- `AdminShell.tsx` gates admin pages through `/auth/me` and `/admin/restaurants-overview`.
- Backend auth supports optional HttpOnly cookie auth when `AUTH_COOKIE_ENABLED=true`, while bearer-token behavior remains available for compatibility.
- RAI-002 adds frontend support for `NEXT_PUBLIC_AUTH_COOKIE_ENABLED=true`; in that mode login removes stale `restaurant_ai_token`, admin requests include browser credentials, and `AdminShell` allows cookie-only sessions to be validated by `/auth/me`.
- RAI-006 adds owner and super-admin dashboard visibility for email notification health.
- RAI-008 adds backend Origin/Referer CSRF protection for unsafe cookie-auth admin mutations while preserving bearer-token compatibility.
- Bearer/localStorage admin auth remains the default when `NEXT_PUBLIC_AUTH_COOKIE_ENABLED` is not true.

## Backend Evidence

- Core models include users, themes, restaurants, restaurant images, menu categories/items, knowledge documents/chunks, FAQs, conversations/messages, contact requests, orders, delivery entities, and order status history.
- Public API supports restaurant lookup, reservations/contact requests, chat, order creation, and order tracking.
- Backend service settings reject disabled public orders/reservations according to restaurant configuration.
- Admin API exposes restaurant, menu, image, loading video, document, FAQ, AI test, conversation, reservation, order, driver, and delivery endpoints.
- Tenant access is enforced through `get_restaurant_for_user` and role checks in backend services.
- RAI-003 adds consolidated tenant-safety evidence for media and document admin edges: image upload, nested image delete, loading-video upload/delete, and document upload/listing.
- RAI-004 makes legacy startup schema mutation explicit local/demo opt-in and directly tests that production/disabled startup paths do not call schema creation or the legacy bridge.
- RAI-005 blocks production configuration when upload storage remains local-only.
- Email notifications for public orders and reservation/contact requests exist in `backend/app/services/notifications.py`.
- `/admin/dashboard` includes non-secret notification health showing configured/missing email alert state.
- RAI-015 adds a protected admin test-email action at `POST /admin/notifications/test-email`; configured operators can send a manual notification test from the dashboard, while missing SMTP config and send failures return safe non-secret statuses.
- RAI-007 hardens `ContactCreate` validation by trimming/bounding public reservation/contact fields, rejecting clearly past machine-readable requested times, and preserving natural-language requested times for compatibility.
- RAI-007 restricts reservation status updates to `new`, `confirmed`, `declined`, and `completed`, with service-level validation and lowercase normalization.
- `ContactOut` is separate from `ContactCreate` so historical reservation records can still serialize even when their requested time is in the past.
- Upload storage now supports local filesystem storage for development/demo and S3-compatible object storage through `STORAGE_PROVIDER=s3`.
- RAI-013 adds S3 config validation, S3-backed save/delete behavior, mocked storage tests, and documentation for bucket/public-base setup.
- RAI-009 adds backend route-level smoke coverage for the first-demo path from owner login to public reservation/order submission, order tracking, and owner dashboard visibility.

## Testing And Quality Evidence

- Backend has tests covering tenant safety, security hardening, auth cookies, CSRF, rate limits, storage, migrations, admin console, admin restaurants, images, documents, loading video, reliability, knowledge flows, and backend demo smoke flow.
- Frontend has tests covering public restaurant pages, production demo fallback, login, cookie-aware auth helpers, admin API request headers/credentials, AdminShell cookie gating, RestaurantSite, Wise & Ayo reservations, ChatWidget, admin components, visual builder, menu builder, theme engine, and schema/theme utilities.
- RAI-011 restores a real frontend lint gate:
  - `pnpm.cmd lint`: passed with `0 errors`, `71 warnings`.
- `pnpm.cmd test`: passed, `28 files`, `163 tests`.
  - `pnpm.cmd exec tsc --noEmit`: passed.
  - `pnpm.cmd build`: passed.
- CI now runs `pnpm run lint` before frontend tests/build.
- RAI-014 adds browser E2E smoke coverage:
- `pnpm.cmd e2e`: passed, `9` Chromium tests;
  - coverage includes Bella Napoli public route/menu navigation, legal routes, mobile quick actions, admin login rendering, login error display, mocked dashboard empty state, and production CSP header checks on public/admin pages;
  - CI installs Playwright Chromium and runs `pnpm run e2e` after frontend build.
- RAI-019 live founder-inspection validation passed:
  - isolated Docker project `restaurantai-rai019-smoke` built and started backend, frontend, and database after a transient package-index retry;
  - backend `/health` and `/health/ready` returned `ok` at Alembic revision `20260629_0002`;
  - Bella Napoli seeded as restaurant ID `1`;
  - customer reservation, global contact request, pickup order, public order tracking, owner visibility, owner tenant restriction, platform-admin visibility, notification missing-config behavior, and browser logout were verified;
  - throwaway smoke containers and volumes were removed without touching default local demo volumes.

## Production Readiness Evidence

- `docs/PRODUCTION_READINESS.md` documents production environment variables, CORS, security headers, auth/rate limiting, OpenAI setup, database migrations, local storage limitations, and deployment gaps.
- Production configuration validation rejects weak/demo JWT secrets, unsafe cookie settings, SQLite production databases, local/demo seed data, startup schema mutation, and local-only upload storage.
- The backend still has a legacy startup migration bridge for local/demo usage, but it requires explicit `AUTO_MIGRATE_ON_STARTUP=true` outside production.
- RAI-010 corrected README local Docker demo instructions so users copy `.env.example` to `.env`; raw Compose fallback values do not seed demo data or auto-create schema.
- RAI-012 verified the documented local Docker demo startup path in an isolated Compose project:
  - Docker `29.5.3` and Compose `v5.1.4` were available after starting Docker Desktop;
  - `docker compose --project-name restaurantai-rai012-smoke --env-file .env.example up --build -d` started `db`, `backend`, and `frontend`;
  - `/health/ready` returned `status: ok` with Alembic revision `20260629_0002`;
  - the public Bella Napoli API, frontend restaurant page, and demo admin login worked;
  - throwaway smoke containers, network, and volumes were removed, while default local volumes stayed untouched.
- The explicit local/demo startup schema bridge now stamps the Alembic head after schema preparation succeeds so local Docker readiness reports the real migration baseline.
- RAI-019 adds a founder inspection guide at `docs/FOUNDER_INSPECTION_GUIDE.md` with exact local start, stop, reset, URL, and credential instructions.
- RAI-017 adds a production frontend Content Security Policy through Next.js headers, with explicit current image/font/style origins, same-origin browser API calls, HTTPS-only configurable extra origins, no wildcard sources, and no production `unsafe-eval`.
- The CSP still allows inline scripts and styles because the current Next.js/static output, JSON-LD snippets, React style attributes, and theme style tags rely on inline execution. This is documented as future CSP debt rather than treated as fully strict nonce-based CSP.
- Production still rejects `STORAGE_PROVIDER=local`; configured `STORAGE_PROVIDER=s3` is now allowed when required S3 settings are present.
- RAI-016 adds a dialect-aware Alembic comparator and migration test so local SQLite `alembic check` no longer reports the intentional `knowledge_chunks.embedding` pgvector/JSON fallback as drift, while normal type comparison remains active elsewhere.

## Known Current Risks From Evidence

- Legal pages are placeholders and must be operator-reviewed before any public real-restaurant launch.
- Durable upload storage code exists, but a real production bucket/CDN/public-base configuration, credentials/runtime identity, CORS, backups, lifecycle rules, and live upload verification are still operator responsibilities before real hosted upload use.
- Production CSP is implemented, but inline script/style allowances remain a known security debt until a future nonce-based architecture task is justified.
- Lint now passes, but warnings remain for image optimization, unused variables, set-state-in-effect, and exhaustive dependencies.
- Cookie-auth admin mutations now have backend Origin/Referer enforcement, but this is not a full synchronizer-token CSRF system and deployments must preserve those headers.
- Bearer/localStorage admin auth remains available by default for local development and compatibility.
- Notification configuration health and a dashboard test-email action are visible, but persisted delivery audit history is not implemented.
- Database migration discipline is Alembic-based and the local pgvector/SQLite drift false positive is covered, but backup/restore drills, practiced production migration runbooks, and real PostgreSQL-backed drift verification are still missing.
- Browser E2E coverage now exists as a small mocked Chromium smoke, but live full-stack browser testing against real backend services and production-like infrastructure is still not implemented.
- The local founder demo is verified, but live full-stack browser testing against a real hosted pilot environment is still not implemented.
- Real production deployment details, backups, monitoring, and incident procedures are not yet implemented in code.
- Reservation/contact data still stores `requested_at` as a loose string rather than normalized date/time fields; RAI-007 validates and bounds incoming data but does not replace the data model.
