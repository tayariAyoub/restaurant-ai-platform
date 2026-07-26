# Current Repository State

Last inspected: 2026-07-26.

Branch inspected: `autonomous/rai-004-alembic-startup-safety`.

Latest implementation commit inspected: `359ad76` - `Make startup database mutation opt-in`.

## Repository Evidence

- The repository contains a Next.js/React frontend, FastAPI backend, Alembic migrations, Docker Compose configuration, and GitHub Actions CI.
- Frontend: Next.js 16, React 19, TypeScript, Tailwind CSS, Vitest.
- Backend: FastAPI, SQLAlchemy, PostgreSQL with pgvector, Alembic, pytest.
- CI exists at `.github/workflows/ci.yml` and runs backend pytest plus frontend tests/build.
- `CONTRIBUTING.md` and `docs/GITHUB_WORKFLOW.md` describe `ai-production-saas-upgrade` as the protected working branch.

## Public Website Evidence

- Public restaurant routes exist under `frontend/app/restaurants/[slug]/` for home, menu, reservations, gallery, contact, events, and order tracking.
- `RestaurantWebsiteClient.tsx` loads backend restaurant data and can fall back to local demo restaurants.
- `RestaurantSite.tsx` renders the standard public restaurant experience and already submits reservations through the public API.
- `WiseAyoTheme.tsx` exists as a premium public demo theme for `wise-and-ayo`.
- RAI-001 now connects the Wise & Ayo reservation form to `/restaurants/${restaurant.slug}/reservations` and respects disabled reservations.
- `mockRestaurants.ts` contains local fallback data for demo restaurants including Bella Napoli and Wise & Ayo.
- German legal placeholder routes exist at `frontend/app/impressum/page.tsx` and `frontend/app/datenschutz/page.tsx`.

## Admin Dashboard Evidence

- Admin app routes exist for dashboard, restaurants, users, builder, restaurant edit, design, menu, images, chatbot, orders, reservations, and customers.
- `AdminShell.tsx` gates admin pages through `/auth/me` and `/admin/restaurants-overview`.
- Backend auth supports optional HttpOnly cookie auth when `AUTH_COOKIE_ENABLED=true`, while bearer-token behavior remains available for compatibility.
- RAI-002 adds frontend support for `NEXT_PUBLIC_AUTH_COOKIE_ENABLED=true`; in that mode login removes stale `restaurant_ai_token`, admin requests include browser credentials, and `AdminShell` allows cookie-only sessions to be validated by `/auth/me`.
- Bearer/localStorage admin auth remains the default when `NEXT_PUBLIC_AUTH_COOKIE_ENABLED` is not true.

## Backend Evidence

- Core models include users, themes, restaurants, restaurant images, menu categories/items, knowledge documents/chunks, FAQs, conversations/messages, contact requests, orders, delivery entities, and order status history.
- Public API supports restaurant lookup, reservations/contact requests, chat, order creation, and order tracking.
- Backend service settings reject disabled public orders/reservations according to restaurant configuration.
- Admin API exposes restaurant, menu, image, loading video, document, FAQ, AI test, conversation, reservation, order, driver, and delivery endpoints.
- Tenant access is enforced through `get_restaurant_for_user` and role checks in backend services.
- RAI-003 adds consolidated tenant-safety evidence for media and document admin edges: image upload, nested image delete, loading video upload/delete, and document upload/listing.
- RAI-004 makes legacy startup schema mutation explicit local/demo opt-in and directly tests that production/disabled startup paths do not call schema creation or the legacy bridge.
- Email notifications for public orders and reservation/contact requests exist in `backend/app/services/notifications.py`.
- Upload storage is currently local-only through `StorageService` and `STORAGE_PROVIDER=local`.

## Testing Evidence

- Backend has tests covering tenant safety, security hardening, auth cookies, rate limits, storage, migrations, admin console, admin restaurants, images, documents, loading video, reliability, and knowledge flows.
- Frontend has tests covering public restaurant pages, login, cookie-aware auth helpers, admin API request headers/credentials, AdminShell cookie gating, RestaurantSite, Wise & Ayo reservations, ChatWidget, admin components, visual builder, menu builder, theme engine, and schema/theme utilities.
- Latest validation during RAI-004:
  - focused startup/config/migration backend tests: 36 tests passed.
  - `python -m pytest`: 172 backend tests passed.
- Current frontend baseline from RAI-002, with no frontend changes in RAI-003 or RAI-004:
  - `pnpm.cmd test`: 26 test files, 153 tests passed.
  - `pnpm.cmd build`: Next.js production build passed.

## Production Readiness Evidence

- `docs/PRODUCTION_READINESS.md` documents production environment variables, CORS, security headers, auth/rate limiting, OpenAI setup, database migrations, local storage limitations, and deployment gaps.
- Production configuration validation rejects weak/demo JWT secrets, unsafe cookie settings, SQLite production databases, local/demo seed data, and startup schema mutation.
- The backend still has a legacy startup migration bridge for local/demo usage, but it now requires explicit `AUTO_MIGRATE_ON_STARTUP=true` outside production.
- Strict Content Security Policy is explicitly not implemented yet.
- Storage provider support is local-only.

## Known Current Risks From Evidence

- Cookie-auth admin sessions are now usable from the frontend, but explicit CSRF-token/origin-check hardening for admin mutations is still future work.
- Bearer/localStorage admin auth remains available by default for local development and compatibility.
- Production upload storage is local-only and not suitable for durable multi-tenant hosting.
- Database migration discipline is Alembic-based, but backup/restore drills and practiced production migration runbooks are still missing.
- Legal pages are placeholders and must be operator-reviewed before public launch.
- Real production deployment details, backups, monitoring, and incident procedures are not yet implemented in code.
- Reservation/contact data still stores `requested_at` as a loose string rather than normalized date/time fields.
