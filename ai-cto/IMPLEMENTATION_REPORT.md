# Implementation Report

Task: RAI-012 - Verify Docker demo startup smoke

Branch: `autonomous/rai-012-docker-demo-startup-smoke`

Engineer: Codex

Attempt: 1

Date: 2026-07-26

## Summary

Verified the documented local Docker demo path with an isolated throwaway Compose project named `restaurantai-rai012-smoke`. The first smoke proved the stack could build and start, but `/health/ready` returned `status: warning` because the local startup schema bridge created tables without creating or stamping the Alembic version table.

Implemented a narrow backend startup fix: when `AUTO_MIGRATE_ON_STARTUP=true` is explicitly enabled in a non-production environment, the legacy local schema bridge now stamps the database to the current Alembic head after `create_all` and the legacy upgrade helper succeed. Production remains protected because the startup schema bridge is still skipped and rejected by config validation in production.

## Files Changed

- `ai-cto/CURRENT_TASK.md`
- `ai-cto/IMPLEMENTATION_REPORT.md`
- `ai-cto/RUN_STATE.json`
- `backend/app/main.py`
- `backend/app/services/migrations.py`
- `backend/tests/test_reliability.py`

## Docker Smoke Evidence

Project name:

```text
restaurantai-rai012-smoke
```

Docker versions:

```powershell
docker --version
docker compose version
```

Results:

- Docker: `Docker version 29.5.3, build d1c06ef`
- Docker Compose: `Docker Compose version v5.1.4`

Rendered Compose config:

```powershell
docker compose --project-name restaurantai-rai012-smoke --env-file .env.example config
```

Relevant config evidence:

- `SEED_DEMO_DATA: "true"`
- `AUTO_MIGRATE_ON_STARTUP: "true"`
- `NEXT_PUBLIC_SHOW_DEMO_CREDENTIALS: "true"`
- `BACKEND_INTERNAL_URL: http://backend:8000`
- isolated volumes: `restaurantai-rai012-smoke_postgres_data`, `restaurantai-rai012-smoke_uploads`

Build and startup:

```powershell
docker compose --project-name restaurantai-rai012-smoke --env-file .env.example up --build -d
```

Result: passed. Compose built the backend and frontend images, created isolated smoke volumes, started `db`, `backend`, and `frontend`, and the database container became healthy.

Container status:

- `restaurantai-rai012-smoke-db-1`: running and healthy
- `restaurantai-rai012-smoke-backend-1`: running on port `8000`
- `restaurantai-rai012-smoke-frontend-1`: running on port `3000`

Backend health:

```powershell
Invoke-RestMethod http://localhost:8000/health
```

Result:

```json
{"status":"ok"}
```

Backend readiness after the fix:

```powershell
Invoke-RestMethod http://localhost:8000/health/ready
```

Result:

```json
{
  "status": "ok",
  "checks": {
    "database": {
      "status": "ok"
    },
    "migrations": {
      "status": "ok",
      "current_revision": "20260629_0002",
      "expected_revision": "20260629_0002"
    }
  }
}
```

Backend log evidence:

- startup emitted the expected local/demo warnings for demo secrets and missing OpenAI key;
- Alembic logged `Running stamp_revision  -> 20260629_0002`;
- application startup completed;
- `/health`, `/health/ready`, `/api/restaurants/bella-napoli`, and `/api/auth/login` returned HTTP `200`.

Public restaurant API:

```powershell
Invoke-RestMethod http://localhost:8000/api/restaurants/bella-napoli
```

Result: passed. Returned `name=Bella Napoli`, `slug=bella-napoli`, and `categories=3`.

Frontend restaurant route:

```powershell
curl.exe -i http://localhost:3000/restaurants/bella-napoli --max-time 20
```

Result: passed. Returned `HTTP/1.1 200 OK` and rendered seeded Bella Napoli data in the response.

Admin demo login:

```powershell
Invoke-RestMethod http://localhost:8000/api/auth/login -Method Post -ContentType "application/json" -Body '{"email":"admin@restaurantai.com","password":"admin12345"}'
```

Result: passed. Returned `token_type=bearer` and a non-empty access token.

Cleanup:

```powershell
docker compose --project-name restaurantai-rai012-smoke --env-file .env.example down -v
docker ps --filter "name=restaurantai-rai012-smoke"
docker volume ls
```

Result: passed. The smoke containers, network, and smoke volumes were removed. Existing default volumes remained present and untouched:

- `restaurant-ai-platform_postgres_data`
- `restaurant-ai-platform_uploads`

## Backend Change

`backend/app/services/migrations.py` now exposes:

- `make_alembic_config(...)`
- `stamp_database_head()`

`backend/app/main.py` calls `stamp_database_head()` only after the explicit local/demo startup schema bridge runs successfully:

1. optional PostgreSQL `vector` extension creation;
2. `Base.metadata.create_all(bind=engine)`;
3. `upgrade_existing_database()`;
4. `stamp_database_head()`.

The disabled and production startup paths still return before schema mutation or stamping.

## Tests Updated

`backend/tests/test_reliability.py` now proves:

- disabled legacy startup does not create schema, run the legacy bridge, or stamp Alembic;
- production does not create schema, run the legacy bridge, or stamp Alembic even if the flag is true;
- local opt-in startup creates schema, runs the legacy bridge, and stamps Alembic;
- PostgreSQL local opt-in still creates the `vector` extension and stamps Alembic.

## Validation

Focused backend reliability and migration tests:

```powershell
cd backend
python -m pytest tests/test_reliability.py tests/test_alembic_migrations.py
```

Result: passed, `13 passed`, `123 warnings`.

Full backend suite:

```powershell
cd backend
python -m pytest
```

Result: passed, `199 passed`, `933 warnings`.

Frontend tests/build:

Not run as standalone commands. RAI-012 changed backend startup/migration behavior and CTO evidence files only. The Docker smoke did verify the production-built frontend container and the public `/restaurants/bella-napoli` route.

Final housekeeping:

```powershell
git diff --check
python -m json.tool ai-cto/RUN_STATE.json
```

Result: passed.

## Risks And Notes

- The Alembic stamp is intentionally limited to the explicit non-production legacy startup path. It does not authorize or enable production startup migrations.
- Stamping a local demo database records that the local bridge has prepared the schema baseline; it is not a replacement for production Alembic migrations.
- Docker Desktop had to be started locally before the smoke could run.
- No default Compose volumes were removed or modified by the smoke.
- No founder-only action was performed.

## Implementation Commit

This report is included in the implementation commit for RAI-012. The final commit hash will be recorded after commit and CTO review.
