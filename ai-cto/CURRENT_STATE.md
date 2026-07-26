# Current Repository State

Last inspected: 2026-07-26.

Branch inspected: `ai-production-saas-upgrade`.

Latest commit inspected: `bcaf664199c7f0e97d2879dc78b93cd6e3e7330a` - `Add Wise & Ayo premium restaurant theme`.

## Repository Evidence

- The repository contains 197 tracked files after excluding generated dependency/cache folders.
- Frontend: Next.js 16, React 19, TypeScript, Tailwind CSS, Vitest.
- Backend: FastAPI, SQLAlchemy, PostgreSQL with pgvector, Alembic, pytest.
- Docker Compose defines `db`, `backend`, and `frontend` services.
- GitHub Actions exists at `.github/workflows/ci.yml` with backend pytest and frontend test/build jobs.
- `CONTRIBUTING.md` and `docs/GITHUB_WORKFLOW.md` describe `ai-production-saas-upgrade` as the protected working branch.

## Public Website Evidence

- Public restaurant routes exist under `frontend/app/restaurants/[slug]/` for home, menu, reservations, gallery, contact, events, and order tracking.
- `RestaurantWebsiteClient.tsx` loads backend restaurant data and can fall back to local demo restaurants.
- `RestaurantSite.tsx` renders the standard public restaurant experience.
- `WiseAyoTheme.tsx` exists as a premium public demo theme for `wise-and-ayo`.
- `mockRestaurants.ts` contains local fallback data for demo restaurants including Bella Napoli and Wise & Ayo.
- German legal placeholder routes exist at `frontend/app/impressum/page.tsx` and `frontend/app/datenschutz/page.tsx`.

## Admin Dashboard Evidence

- Admin app routes exist for dashboard, restaurants, users, builder, restaurant edit, design, menu, images, chatbot, orders, reservations, and customers.
- `AdminShell.tsx` gates admin pages through `/auth/me` and `/admin/restaurants-overview`.
- Frontend login stores the returned bearer token in `localStorage` under `restaurant_ai_token`.
- Backend auth also supports optional HttpOnly cookie auth when `AUTH_COOKIE_ENABLED=true`, but bearer-token behavior remains the default.

## Backend Evidence

- Core models include users, themes, restaurants, restaurant images, menu categories/items, knowledge documents/chunks, FAQs, conversations/messages, contact requests, orders, delivery entities, and order status history.
- Public API supports restaurant lookup, reservations/contact requests, chat, order creation, and order tracking.
- Backend service settings reject disabled public orders/reservations according to restaurant configuration.
- Admin API exposes restaurant, menu, image, loading video, document, FAQ, AI test, conversation, reservation, order, driver, and delivery endpoints.
- Tenant access is enforced through `get_restaurant_for_user` and role checks in backend services.
- Email notifications for public orders and reservation/contact requests exist in `backend/app/services/notifications.py`.
- Upload storage is currently local-only through `StorageService` and `STORAGE_PROVIDER=local`.

## Testing Evidence

- Backend has 15 test files, including tenant safety, security hardening, auth cookies, rate limits, storage, migrations, admin console, admin restaurants, images, documents, loading video, reliability, and knowledge tests.
- Frontend has 22 test files covering public restaurant pages, login, RestaurantSite, ChatWidget, admin components, visual builder, menu builder, theme engine, and schema/theme utilities.
- CI runs backend pytest and frontend tests/build.

## Production Readiness Evidence

- `docs/PRODUCTION_READINESS.md` documents production environment variables, CORS, security headers, auth/rate limiting, OpenAI setup, database migrations, local storage limitations, and deployment gaps.
- Production configuration validation rejects weak/demo JWT secrets, unsafe cookie settings, SQLite production databases, local/demo seed data, and startup schema mutation.
- The backend still has a local/demo startup migration bridge for non-production usage.
- Strict Content Security Policy is explicitly not implemented yet.
- Storage provider support is local-only.

## Known Current Risks From Evidence

- Admin auth still relies on localStorage bearer tokens in the frontend by default, despite optional backend cookie auth support.
- The Wise & Ayo reservation form currently behaves as a local theme interaction rather than a verified API-backed reservation flow.
- Production upload storage is local-only and not suitable for durable multi-tenant hosting.
- Database migration discipline needs a production-safe path that does not rely on local startup mutation.
- Legal pages are placeholders and must be operator-reviewed before public launch.
- Real production deployment details, backups, monitoring, and incident procedures are not yet implemented in code.
