# Current CTO Task

## Task ID

`RAI-004`

## Title

Make startup database mutation explicitly local-only and directly tested.

## State

`APPROVED`

Implementation commit: `359ad76` - `Make startup database mutation opt-in`.

CTO decision: `APPROVED`.

## Problem

RestaurantAI has Alembic migrations and production documentation says schema changes must be run explicitly, but the backend still has a legacy startup compatibility path that can call `Base.metadata.create_all()` and `upgrade_existing_database()`. The current production guard is mostly centralized in `should_run_legacy_startup_migrations()`, but startup behavior itself is not directly tested and non-production defaults still run the legacy bridge unless configured otherwise.

For production readiness, database schema mutation must be intentional. The application should default toward Alembic-managed startup, while preserving an explicit local/demo escape hatch.

## Repository Evidence

- `backend/app/main.py` calls `prepare_database_for_startup()` during FastAPI lifespan startup.
- `prepare_database_for_startup()` can call `Base.metadata.create_all(bind=engine)` and `upgrade_existing_database()` when `should_run_legacy_startup_migrations(settings)` returns true.
- `backend/app/core/config.py` currently returns false for production in `should_run_legacy_startup_migrations()` and rejects `AUTO_MIGRATE_ON_STARTUP=true` in production.
- `backend/tests/test_config_validation.py` tests the helper behavior, but no test directly proves `prepare_database_for_startup()` avoids schema mutation when startup migration is disabled or production-like.
- `.env.example`, `docker-compose.yml`, `README.md`, `docs/DATABASE_MIGRATIONS.md`, and `docs/PRODUCTION_READINESS.md` describe `AUTO_MIGRATE_ON_STARTUP` as a local/demo compatibility bridge.
- `backend/tests/test_alembic_migrations.py` already proves Alembic can create the current schema on SQLite.
- `backend/app/core/health.py` treats missing Alembic version state as an error when legacy startup migration mode is not active.

## Affected Users

- Restaurant owners and Ayoub during pilots, because accidental production schema mutation risks downtime or data integrity issues.
- Future operators, because startup behavior must be predictable before hosted deployments.
- Developers, because local demo convenience should remain possible but explicit.

## Business Value

This reduces production data-integrity risk and makes the platform more credible for first paid pilots. A sellable SaaS cannot silently mutate production schema on app boot.

## Exact Scope

Implement a small, evidence-backed startup safety improvement:

- Make legacy startup schema mutation opt-in outside production instead of defaulting on when unset.
- Keep production hard-blocked from running legacy startup mutations even if `AUTO_MIGRATE_ON_STARTUP=true`.
- Keep explicit local/demo compatibility available through `AUTO_MIGRATE_ON_STARTUP=true`.
- Add direct backend tests for `prepare_database_for_startup()` proving:
  - no schema create/legacy bridge is called when disabled;
  - no schema create/legacy bridge is called in production even when the flag is true;
  - local/demo explicit opt-in still calls the compatibility path;
  - PostgreSQL vector extension creation is only attempted on the legacy opt-in path.
- Update environment/docs text minimally so local developers know `AUTO_MIGRATE_ON_STARTUP=true` is optional local/demo behavior and production must run Alembic explicitly.

Likely files:

- `backend/app/core/config.py`
- `backend/app/main.py` only if a small injection/testability change is necessary
- `backend/tests/test_config_validation.py`
- a backend startup/reliability test file if more appropriate
- `.env.example`
- `docker-compose.yml`
- `README.md`
- `docs/DATABASE_MIGRATIONS.md`
- `docs/PRODUCTION_READINESS.md`
- `ai-cto/IMPLEMENTATION_REPORT.md`
- `ai-cto/RUN_STATE.json`

## Acceptance Criteria

- Production mode never runs `Base.metadata.create_all()` or `upgrade_existing_database()` from application startup.
- Unset `AUTO_MIGRATE_ON_STARTUP` does not run legacy schema mutation by default.
- Local/demo users can still intentionally enable legacy startup mutation with `AUTO_MIGRATE_ON_STARTUP=true`.
- Existing Alembic migration tests still pass.
- Readiness behavior remains consistent: missing Alembic state is allowed only when legacy local mode is explicitly active.
- No database schema or Alembic migration files are changed.
- No frontend, admin UI, public website, auth, order/reservation, pricing, legal, deployment, DNS, secret, or customer-communication behavior changes.

## Tests Required

Run focused backend tests:

```powershell
cd backend
python -m pytest tests/test_config_validation.py tests/test_reliability.py tests/test_alembic_migrations.py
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

- Do not create or modify Alembic migration revisions.
- Do not execute production migrations or destructive database operations.
- Do not touch frontend, admin dashboard, public website, ordering, reservations, notifications, payments, pricing, legal pages, domains, DNS, or customer communication.
- Do not remove the local/demo compatibility path entirely.
- Do not weaken readiness checks.
- Do not remove or skip tests to get a pass.
- Do not merge, deploy, force-push, or expose secrets.

## Risks

- Changing the default from legacy-on to legacy-off may require local developers to set `AUTO_MIGRATE_ON_STARTUP=true` or run Alembic explicitly.
- Startup tests must mock the real database engine carefully to avoid accidental database work.
- Documentation must be clear enough that local demos remain usable.

## Completion Evidence

Codex must provide:

- files changed;
- exact startup rules after the change;
- tests added/updated;
- validation command results;
- final git status;
- implementation commit hash;
- note that no merge, deployment, production migration, destructive database operation, or founder-only action occurred.
