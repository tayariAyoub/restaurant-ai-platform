# Current CTO Task

## Task ID

`RAI-012`

## Title

Verify the documented Docker demo startup path in an isolated Compose project.

## State

`READY_FOR_ENGINEERING`

## Problem

RAI-010 found that the Docker demo startup path had been documented but not live-verified. RAI-011 closed the broken lint gate, so the next highest safe release blocker is proving that a founder-led local Docker demo can actually start, migrate/seed local demo data, serve the public restaurant website, and allow admin login.

This matters because a first restaurant-owner demo can fail before the product is shown if Docker startup, migrations, seed data, or frontend/backend connectivity are wrong.

## Repository Evidence

- `README.md` instructs local users to copy `.env.example` to `.env` and run `docker compose up --build`.
- `.env.example` intentionally sets:
  - `SEED_DEMO_DATA=true`;
  - `AUTO_MIGRATE_ON_STARTUP=true`;
  - demo admin and owner credentials;
  - `BACKEND_INTERNAL_URL=http://backend:8000`;
  - `NEXT_PUBLIC_SHOW_DEMO_CREDENTIALS=true`.
- `docker-compose.yml` defines `db`, `backend`, and `frontend` services with local named volumes.
- Backend exposes `/health`, `/health/live`, and `/health/ready`.
- Docker is available on this machine after starting Docker Desktop.
- Default project volumes already exist, so the smoke must use a unique Compose project name and must not touch existing default volumes.

## Affected Users

- Ayoub as founder/demo operator.
- Restaurant owner prospects watching the first demo.
- Future engineers validating the local release path.

## Business Value

This task reduces first-demo operational risk. A verified Docker demo path gives Ayoub a repeatable way to open the product, show the public restaurant website, and sign into admin before outreach.

## Exact Scope

Allowed:

- Start an isolated throwaway Docker Compose project using the existing `docker-compose.yml` and `.env.example` values.
- Use a unique project name, such as `restaurantai-rai012-smoke`.
- Build images when required by Compose.
- Verify backend health/readiness endpoints.
- Verify the frontend serves the public Bella Napoli demo route.
- Verify public restaurant API data exists.
- Verify demo admin login through the backend API.
- Capture relevant container status/log snippets.
- Remove only the throwaway Compose project and volumes created by this smoke.
- Update docs only if the verified behavior shows a small documentation correction is required.
- Update CTO operating files and implementation evidence.

Not allowed:

- Use the default Compose project name for the smoke.
- Touch, remove, or reuse existing default `restaurant-ai-platform_*` volumes.
- Run production deployment.
- Merge into `main` or `ai-production-saas-upgrade`.
- Force-push.
- Change production secrets.
- Run destructive operations against any non-throwaway database or volume.
- Change backend/frontend product behavior unless the startup smoke exposes a small isolated blocker.
- Add paid external infrastructure.

## Acceptance Criteria

1. Docker daemon availability is verified.
2. The smoke uses a unique Compose project name.
3. The rendered Compose config with `.env.example` values shows demo seed and startup migration enabled.
4. `docker compose up --build -d` succeeds for the throwaway project.
5. Backend `/health` returns HTTP success.
6. Backend `/health/ready` returns ready success after startup.
7. Public restaurant API for `bella-napoli` returns seeded restaurant data.
8. Frontend route `/restaurants/bella-napoli` returns HTTP success.
9. Admin login API accepts the demo super-admin credentials from `.env.example`.
10. Smoke resources created by this task are cleaned up with the same unique project name.
11. Existing default Compose volumes remain untouched.
12. Validation evidence is recorded in `ai-cto/IMPLEMENTATION_REPORT.md`.

## Tests And Validation Required

Run from repository root:

```powershell
docker --version
docker compose version
docker compose --project-name restaurantai-rai012-smoke --env-file .env.example config
docker compose --project-name restaurantai-rai012-smoke --env-file .env.example up --build -d
```

Then verify:

```powershell
Invoke-RestMethod http://localhost:8000/health
Invoke-RestMethod http://localhost:8000/health/ready
Invoke-RestMethod http://localhost:8000/api/restaurants/bella-napoli
Invoke-WebRequest http://localhost:3000/restaurants/bella-napoli
Invoke-RestMethod http://localhost:8000/api/auth/login -Method Post -ContentType "application/json" -Body '{"email":"admin@restaurantai.com","password":"admin12345"}'
```

Cleanup:

```powershell
docker compose --project-name restaurantai-rai012-smoke --env-file .env.example down -v
```

Final checks:

```powershell
docker ps
docker volume ls
git diff --check
python -m json.tool ai-cto/RUN_STATE.json
```

Run frontend/backend tests only if code or shared operational files change. A pure Docker verification/documentation task does not require full unit suites unless implementation changes product code.

## Risks

- Image builds may take time.
- Local ports `3000`, `8000`, or `5432` could become occupied during the smoke.
- Docker startup may fail due local Docker Desktop state rather than repository code. Record this honestly if it happens.
- Cleanup must target only the unique smoke project.

## Completion Evidence

Codex must write `ai-cto/IMPLEMENTATION_REPORT.md` with:

- project name used;
- Docker/Compose versions;
- rendered config evidence for demo seed and startup migration flags;
- startup/build result;
- health/readiness result;
- public API result;
- frontend route result;
- admin login result;
- cleanup result;
- whether existing default volumes remained untouched;
- files changed;
- validation commands and results;
- confirmation that no founder-only action occurred.
