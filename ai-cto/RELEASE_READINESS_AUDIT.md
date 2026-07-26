# RestaurantAI Release Readiness Audit

Task: `RAI-010`

Audit date: 2026-07-26

Audited branch: `autonomous/rai-010-release-readiness-audit`

Base branch: `autonomous-integration`

Base commit when audit began: `a683296` - `Plan RAI-010 release readiness audit`

## 1. Executive Summary

RestaurantAI is meaningfully stronger than the original project state. The backend has broad automated coverage, production configuration now fails closed for several dangerous settings, public order/reservation service settings are enforced server-side, owner notification health is visible, admin cookie sessions are supported, CSRF origin protection exists for cookie-auth admin mutations, and route-level smoke coverage exercises the first-demo customer/owner path.

The product is not yet ready for a real first restaurant pilot. The decisive blocker is that the configured frontend lint quality gate fails. RAI-010 also found several pilot-blocking conditions: production upload storage is intentionally blocked because only local storage is implemented, legal/operator pages are placeholders requiring founder/operator/legal approval, and the local Docker demo path needed documentation correction and still needs a live startup smoke verification in an isolated environment.

Two small high-risk issues were fixed during this audit:

- production public pages no longer silently serve mock restaurant data by default when no backend URL is configured;
- frontend TypeScript validation now passes for the theme engine test fixture.

## 2. Final Readiness Verdict

`NOT_READY_FOR_PILOT`

The verdict is negative because a required frontend validation command fails and several pilot blockers remain. The RAI-010 audit task itself can still be approved if the audit evidence, small fixes, and follow-up backlog are complete.

## 3. Validated System State

- Git base was verified before the task branch was created: `autonomous-integration` was clean and matched `origin/autonomous-integration`.
- RAI-001 through RAI-009 approval history is present on the autonomous integration line.
- RAI-010 was planned on `autonomous-integration`, then implemented on `autonomous/rai-010-release-readiness-audit`.
- Backend app: FastAPI, SQLAlchemy, Alembic, pytest.
- Frontend app: Next.js 16, React 19, TypeScript, Tailwind CSS, Vitest.
- Docker Compose config renders successfully.
- No production deployment, destructive database operation, secret exposure, force-push, or merge into `main` / `ai-production-saas-upgrade` was performed.

## 4. Test And Build Evidence

Backend:

- `python -m pytest`: passed, `199 passed`.
- `python -m pytest tests/test_alembic_migrations.py -q`: passed, `2 passed`.
- `python -m pytest tests/test_auth_cookies.py tests/test_security_hardening.py tests/test_csrf_protection.py -q`: passed, `21 passed`.
- `python -m pytest tests/test_tenant_safety.py -q`: passed, `73 passed`.
- `python -m pytest tests/test_storage.py tests/test_config_validation.py -q`: passed, `37 passed`.
- `python -m pytest tests/test_admin_console.py tests/test_demo_smoke.py -q`: passed, `10 passed`.

Frontend:

- `pnpm.cmd test`: passed, `27 files`, `156 tests`.
- `pnpm.cmd exec tsc --noEmit`: passed after fixing the typed test fixture.
- `pnpm.cmd build`: passed.
- `pnpm.cmd lint`: failed. The script is `"next lint"` and Next.js 16 reports `Invalid project directory provided, no such directory: ...\frontend\lint`.

Docker/local configuration:

- `docker --version`: available.
- `docker compose version`: available.
- `docker compose config`: passed.
- `docker compose up` was not run because the audit avoided creating or mutating local Docker volumes during a release-readiness inspection.

Alembic:

- The repository migration test proves a clean SQLite database can be upgraded through Alembic.
- A manual temporary SQLite `python -m alembic upgrade head` succeeded when required settings were provided.
- `python -m alembic check` reported an expected dialect mismatch for `knowledge_chunks.embedding` because SQLite uses JSON while the model declares `Vector(1536)`.

## 5. Core-Flow Matrix

| Flow | Evidence | Status |
| --- | --- | --- |
| Public restaurant page | Route/component tests and backend restaurant detail smoke coverage | Works with tests |
| Production demo fallback | RAI-010 changed production fallback to require explicit `NEXT_PUBLIC_DEMO_FALLBACK=true` | Fixed in audit |
| Menu display | Public page tests and restaurant data tests cover rendered demo restaurant content | Works with tests |
| Public reservation/contact request | Backend smoke test creates a reservation; RAI-007 validation tests cover trimming, bounds, and past-time rejection | Works with tests |
| Public pickup order | Backend smoke test creates a pickup order and owner sees it | Works with tests |
| Public order tracking | Backend smoke test retrieves created order tracking | Works with tests |
| AI chat | Backend service exists and config warns when OpenAI is absent | Conditional |
| Owner login | Auth/cookie/security tests and smoke test cover login and `/auth/me` | Works with tests |
| Owner dashboard | Admin console and smoke tests cover dashboard access and visible orders/reservations | Works with tests |
| Menu/admin workflows | Admin pages and component tests exist | Partially tested |
| Uploads | Local storage service and tests exist; production rejects local storage | Not production-ready |
| Notifications | Email notification service and owner health display exist | Configured-path tested, deliverability not proven |

## 6. Security Findings

### RAI010-HIGH-001 - Frontend lint quality gate is broken

- Severity: `HIGH`
- Repository evidence: `frontend/package.json` defines `"lint": "next lint"`. Running `pnpm.cmd lint` fails with `Invalid project directory provided, no such directory: ...\frontend\lint`.
- Affected user: founder, engineer, future restaurant owner indirectly.
- Business impact: a configured release quality gate cannot pass, so the team cannot honestly claim full frontend validation is green.
- Recommended resolution: add a Next.js 16-compatible ESLint setup or replace the script with a real supported lint command. Do not remove linting or bypass failures.
- Blocks pilot: yes.
- Founder approval required: no.

### RAI010-HIGH-005 - Production could silently serve mock restaurant data by default

- Severity: `HIGH`
- Repository evidence: before RAI-010, `frontend/lib/mockRestaurants.ts` allowed production mock fallback when `BACKEND_INTERNAL_URL` was missing. Tests expected Bella Napoli and Wise & Ayo to render in production without an explicit fallback flag.
- Affected user: restaurant owner, public customer.
- Business impact: a production configuration mistake could show fake/demo restaurant content instead of a clear failure, creating trust and legal/commercial risk.
- Recommended resolution: require explicit `NEXT_PUBLIC_DEMO_FALLBACK=true` for production demo fallback.
- Blocks pilot: no, fixed in RAI-010.
- Founder approval required: no.

### RAI010-MEDIUM-004 - Rate limiting is in-memory per process

- Severity: `MEDIUM`
- Repository evidence: backend rate limiting is implemented in process memory and tested.
- Affected user: public customers, restaurant owner.
- Business impact: acceptable for one small controlled pilot, but inconsistent under multi-process or multi-instance deployment.
- Recommended resolution: move rate limiting to Redis or managed infrastructure before serious production traffic.
- Blocks pilot: no for a single-instance controlled pilot.
- Founder approval required: no, unless paid infrastructure choice is required.

### RAI010-MEDIUM-005 - Strict browser Content Security Policy is not implemented

- Severity: `MEDIUM`
- Repository evidence: `docs/PRODUCTION_READINESS.md` states strict CSP is not implemented; backend security headers exist but do not provide a full CSP.
- Affected user: public customers and restaurant owners.
- Business impact: leaves extra browser-side hardening work before public launch.
- Recommended resolution: add and test a production CSP compatible with Next.js assets, images, API calls, and uploads.
- Blocks pilot: no for private controlled demo, yes before broader public launch.
- Founder approval required: no.

## 7. Data And Migration Findings

### RAI010-HIGH-002 - Durable production upload storage is not implemented

- Severity: `HIGH`
- Repository evidence: `backend/app/services/storage.py` only supports `LocalStorageProvider`; production config rejects `STORAGE_PROVIDER=local`.
- Affected user: restaurant owner uploading images, loading videos, and AI knowledge documents.
- Business impact: a hosted pilot that needs uploads cannot start in production mode. The app fails safe instead of letting production files silently disappear.
- Recommended resolution: implement durable S3-compatible storage or explicitly scope the first demo to a controlled non-production environment without owner uploads.
- Blocks pilot: yes for a real hosted production pilot; conditional for a guided local/private demo.
- Founder approval required: no for implementation, possibly yes for paid storage vendor/account decisions.

### RAI010-MEDIUM-001 - Alembic autogenerate check is noisy on SQLite vector columns

- Severity: `MEDIUM`
- Repository evidence: `python -m alembic upgrade head` succeeded on temporary SQLite with required settings, but `python -m alembic check` reported `knowledge_chunks.embedding` as JSON versus `Vector(1536)`.
- Affected user: engineering team.
- Business impact: migration drift checks are harder to trust in SQLite because pgvector is intentionally represented differently outside PostgreSQL.
- Recommended resolution: add a dialect-aware migration check or run migration drift verification against an isolated PostgreSQL database.
- Blocks pilot: no, because repository migration tests pass and upgrade initializes a clean database.
- Founder approval required: no.

### RAI010-MEDIUM-006 - Reservation/contact requested time remains a loose string

- Severity: `MEDIUM`
- Repository evidence: RAI-007 hardened `ContactCreate`, but current state notes `requested_at` is still string-based rather than normalized date/time fields.
- Affected user: restaurant owner.
- Business impact: owners may need clearer sorting, reminders, and calendar-style workflows as real request volume grows.
- Recommended resolution: add normalized optional reservation date/time fields in a planned migration after first blockers are closed.
- Blocks pilot: no.
- Founder approval required: no, unless destructive data migration is proposed.

## 8. Infrastructure Findings

### RAI010-HIGH-004 - Docker demo startup path was contradicted and still needs live startup verification

- Severity: `HIGH`
- Repository evidence: `docker compose config` shows safer defaults with `SEED_DEMO_DATA=false` and `AUTO_MIGRATE_ON_STARTUP=false`. The README previously said no `.env` file was needed for the demo. RAI-010 corrected the README to require copying `.env.example`.
- Affected user: founder, demo operator, evaluating restaurant owner indirectly.
- Business impact: a demo can fail before the product is even shown if schema/data startup expectations are wrong.
- Recommended resolution: keep the README correction and add an isolated Docker startup smoke that verifies backend health, frontend health, migrations, and seeded demo credentials without touching persistent production data.
- Blocks pilot: yes until the exact demo startup path is verified.
- Founder approval required: no.

### RAI010-MEDIUM-002 - Browser E2E and accessibility coverage are missing

- Severity: `MEDIUM`
- Repository evidence: no Playwright/Cypress/a11y scripts are present in `frontend/package.json`; RAI-009 covers backend route-level smoke but not real browser behavior.
- Affected user: public customers and restaurant owners using the UI.
- Business impact: component tests can miss broken routing, focus behavior, forms, responsive layout, and browser-only failures.
- Recommended resolution: add a small Playwright smoke suite for public restaurant page, reservation, pickup order, login, dashboard, orders, and reservations.
- Blocks pilot: no if a manual browser walkthrough is performed before the demo; should be completed soon.
- Founder approval required: no.

### RAI010-MEDIUM-003 - Notification deliverability is not proven end-to-end

- Severity: `MEDIUM`
- Repository evidence: notification service and admin health display exist; tests mock notification behavior. No test-email action or delivery audit trail exists.
- Affected user: restaurant owner.
- Business impact: missed order/reservation notifications are a major trust failure during a pilot.
- Recommended resolution: add owner-visible test-send and basic notification event logging before depending on email alerts operationally.
- Blocks pilot: no if Ayoub verifies SMTP manually before each demo.
- Founder approval required: no, unless email provider or sender domain decisions are needed.

## 9. UX, Mobile And Accessibility Findings

- Public restaurant UI has component and route tests, but no automated mobile browser screenshots or accessibility checks.
- The mobile quick-action bar was added before the autonomous cycles and is in the integration history.
- German metadata and legal routes exist, but legal content remains placeholder-only.
- Admin owner workflows have improved dashboard notification health, but still need first-time owner guidance and browser-level smoke coverage.

## 10. Pilot-Operation Findings

- The product is useful enough for a guided founder-led demo, especially if Ayoub controls the demo environment and manually verifies order/reservation emails.
- It is not ready for an unsupervised restaurant pilot.
- The first demo should use a known demo restaurant, prechecked credentials, a freshly migrated database, tested SMTP config, and no promise that uploads are production-durable.
- Founder/operator approval is required before using legal pages publicly.

## 11. Blockers

1. `RAI010-HIGH-001`: frontend lint command fails.
2. `RAI010-HIGH-002`: production upload storage is not durable and production correctly blocks local storage.
3. `RAI010-HIGH-003`: legal/operator pages are placeholders.
4. `RAI010-HIGH-004`: Docker/local demo startup path needs live isolated verification.

### RAI010-HIGH-003 - Legal/operator pages are placeholders

- Severity: `HIGH`
- Repository evidence: `frontend/app/impressum/page.tsx` and `frontend/app/datenschutz/page.tsx` are professional German placeholder pages and warn that content must be adapted and reviewed before publication.
- Affected user: founder, restaurant operator, public customer.
- Business impact: a German public pilot cannot rely on placeholder legal text as final operator legal compliance.
- Recommended resolution: founder/operator/legal review must provide real operator identity, address, contact, tax details if applicable, and privacy-policy specifics before public launch.
- Blocks pilot: yes for any public real-restaurant pilot.
- Founder approval required: yes.

## 12. Conditions

These conditions would be required even after the four blockers are closed:

- Use explicit production environment values; never use demo secrets or demo passwords.
- Run Alembic migrations intentionally before production startup.
- Verify SMTP delivery with the real recipient before accepting real public orders/reservations.
- Keep `NEXT_PUBLIC_DEMO_FALLBACK` disabled for production real restaurants.
- Start with a single controlled restaurant and a clear manual support/rollback path.
- Perform a manual mobile and desktop browser walkthrough until automated browser E2E exists.

## 13. Non-Blocking Improvements

### RAI010-LOW-001 - Copy and encoding polish remains

- Severity: `LOW`
- Repository evidence: repository copy contains minor polish issues, including `Maītre d'.` in README/admin copy.
- Affected user: founder and demo viewer.
- Business impact: does not break functionality but makes the product feel less finished.
- Recommended resolution: perform a copy/encoding pass after hard blockers are closed.
- Blocks pilot: no.
- Founder approval required: no.

Additional later improvements:

- stricter CSP;
- Redis-backed rate limits for scaled deployments;
- browser E2E and accessibility checks;
- owner-visible notification test and audit trail;
- normalized reservation date/time model;
- backup/restore drill documentation;
- admin onboarding/actionability improvements.

## 14. Recommended Next Tasks

1. Fix the broken frontend lint quality gate without weakening validation.
2. Add an isolated Docker startup smoke for the documented local demo path.
3. Implement durable S3-compatible upload storage or formally scope uploads out of the first pilot.
4. Add founder/operator legal-content handoff tracking for Impressum/Datenschutz.
5. Add a small browser E2E smoke for public reservation, pickup order, login, dashboard, orders, and reservations.
6. Add owner-visible notification test-send and minimal delivery audit events.
7. Add a PostgreSQL-backed migration drift check for pgvector-aware schema confidence.
8. Add production CSP.
9. Improve first-owner dashboard actionability.
10. Perform a copy and German-language polish pass.

## 15. Exact Commands And Evidence

Repository/base:

```powershell
git fetch origin --prune
git status --short --branch
git rev-parse HEAD
git rev-parse origin/autonomous-integration
python -m json.tool ai-cto/RUN_STATE.json
```

Result: base was clean and matched origin before RAI-010 planning; `RUN_STATE.json` parsed successfully.

Backend:

```powershell
cd backend
python -m pytest
python -m pytest tests/test_alembic_migrations.py -q
python -m pytest tests/test_auth_cookies.py tests/test_security_hardening.py tests/test_csrf_protection.py -q
python -m pytest tests/test_tenant_safety.py -q
python -m pytest tests/test_storage.py tests/test_config_validation.py -q
python -m pytest tests/test_admin_console.py tests/test_demo_smoke.py -q
```

Result: all listed backend pytest commands passed.

Frontend:

```powershell
cd frontend
pnpm.cmd test
pnpm.cmd exec tsc --noEmit
pnpm.cmd lint
pnpm.cmd build
```

Result: tests, standalone TypeScript, and build passed. Lint failed because the script invokes unsupported `next lint` behavior with the installed Next.js version.

Docker/local configuration:

```powershell
docker --version
docker compose version
docker compose config
```

Result: Docker and Compose are available; rendered Compose config succeeded and confirmed safe default values. Live startup was not run during this audit.

Small fixes implemented:

- `frontend/lib/mockRestaurants.ts`: production demo fallback now returns `false` unless explicitly enabled.
- `frontend/app/restaurants/[slug]/restaurantPageData.test.ts`: production fallback tests now verify explicit opt-in.
- `frontend/app/restaurants/[slug]/page.test.tsx`: production page behavior now expects a clear not-found state when backend data is unavailable and demo fallback is not explicitly enabled.
- `frontend/components/engine/PageRenderer.test.tsx`: `baseSettings` uses `as const` so TypeScript validation accepts literal visibility values.
- `README.md`: Docker demo quickstart now tells local users to copy `.env.example` to `.env` and explains why raw Compose defaults do not seed or migrate.
