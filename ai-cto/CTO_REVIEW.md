# CTO Review

Task: RAI-012 - Verify the documented Docker demo startup path

Branch: `autonomous/rai-012-docker-demo-startup-smoke`

Implementation commit reviewed: `0ca4149`

Review date: 2026-07-26

Decision: `APPROVED`

Product readiness verdict after this task: `NOT_READY_FOR_PILOT`

## Review Evidence

- Inspected the committed diff against `autonomous-integration`.
- Confirmed the Docker smoke used the isolated Compose project name `restaurantai-rai012-smoke`.
- Confirmed the smoke did not use or remove the default `restaurant-ai-platform_*` volumes.
- Confirmed the smoke built and started `db`, `backend`, and `frontend`.
- Confirmed `/health` returned `status: ok`.
- Confirmed `/health/ready` now returns `status: ok` with Alembic revision `20260629_0002`.
- Confirmed the public restaurant API returned seeded Bella Napoli data with `3` categories.
- Confirmed the frontend `/restaurants/bella-napoli` route returned HTTP `200`.
- Confirmed admin demo login returned a bearer access token.
- Confirmed smoke containers, network, and throwaway volumes were removed with `docker compose --project-name restaurantai-rai012-smoke ... down -v`.

## Code Review

- `backend/app/main.py` now calls `stamp_database_head()` only after the explicit local/demo startup schema path succeeds.
- `backend/app/services/migrations.py` adds a small Alembic config helper and a `stamp_database_head()` wrapper around `alembic.command.stamp(..., "head")`.
- The production-disabled path remains guarded by `should_run_legacy_startup_migrations(settings)`, so production still skips startup schema mutation and stamping.
- No route paths, API payloads, auth behavior, tenant isolation checks, frontend UI, admin dashboard, pricing, legal content, deployment settings, or production secrets changed.

## Validation Reviewed

Docker and Compose:

- `docker --version`: `Docker version 29.5.3, build d1c06ef`.
- `docker compose version`: `Docker Compose version v5.1.4`.
- `docker compose --project-name restaurantai-rai012-smoke --env-file .env.example config`: passed and showed demo seed/startup migration flags enabled for the isolated local demo.
- `docker compose --project-name restaurantai-rai012-smoke --env-file .env.example up --build -d`: passed.

Runtime smoke:

- `/health`: passed.
- `/health/ready`: passed with current and expected revision `20260629_0002`.
- `/api/restaurants/bella-napoli`: passed.
- `/restaurants/bella-napoli`: passed with HTTP `200`.
- `/api/auth/login` with `.env.example` demo admin credentials: passed.

Backend tests:

- `python -m pytest tests/test_reliability.py tests/test_alembic_migrations.py`: passed, `13 passed`, `123 warnings`.
- `python -m pytest`: passed, `199 passed`, `933 warnings`.

Housekeeping:

- `git diff --check`: passed.
- `python -m json.tool ai-cto/RUN_STATE.json`: passed.

Frontend tests/build:

- Not required as standalone commands because RAI-012 changed backend startup/migration behavior and CTO evidence files only.
- The Docker smoke did exercise the production-built frontend container and public restaurant route.

## Risk Review

The main risk is that Alembic stamping can hide drift if misused. CTO accepts this implementation because the stamp is only reached through the already-explicit non-production legacy startup path and only after the local schema bridge succeeds. Production remains blocked from automatic startup migration by config validation and by `should_run_legacy_startup_migrations`.

This task closes the Docker demo startup blocker from RAI-010. The product is still not pilot-ready because durable production upload storage and real operator/legal readiness remain unresolved.

## Follow-Up Required

- Integrate RAI-012 into `autonomous-integration`.
- Preserve the RAI-012 task branch for founder review.
- Do not merge into `main` or `ai-production-saas-upgrade`.
- Do not deploy.
- Next highest safe blocker: durable upload storage decision/implementation or a founder-approved formal scope-out before real hosted pilot.
