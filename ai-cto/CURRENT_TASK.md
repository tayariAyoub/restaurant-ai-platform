# Current CTO Task

## Task ID

`RAI-005`

## Title

Block production startup when upload storage is local-only.

## State

`APPROVED`

Implementation commit: `19e974b` - `Block production local upload storage`.

CTO decision: `APPROVED`.

## Problem

RestaurantAI lets owners upload restaurant images, loading videos, and AI knowledge documents. The repository currently implements only local filesystem storage through `StorageService` and serves files from `/uploads`. That is acceptable for local demos, but unsafe for real hosted production unless the host has an intentional durable shared volume strategy. The current configuration validation rejects unsupported storage providers, but it does not reject `APP_ENV=production` with `STORAGE_PROVIDER=local`.

Because no production-suitable object storage provider exists in the codebase yet, the safest production-readiness step is to hard-block production startup for local-only upload storage rather than silently allowing uploads that may be lost on redeploys, container replacement, or multi-instance hosting.

## Repository Evidence

- `backend/app/services/storage.py` implements `LocalStorageProvider` and `StorageService`.
- `get_storage_service()` supports only `settings.storage_provider == "local"` and raises for any other provider.
- `backend/app/main.py` mounts `/uploads` from `settings.upload_dir`.
- Admin image, loading video, and document routes depend on this storage path.
- `backend/tests/test_storage.py` covers local upload validation and safe filenames.
- `backend/app/core/config.py` rejects unknown `STORAGE_PROVIDER` values but currently permits `local` in production.
- `docs/PRODUCTION_READINESS.md` says `STORAGE_PROVIDER` currently supports only local.
- `README.md` lists object storage as a remaining public-launch gap.

## Affected Users

- Restaurant owners whose uploaded photos, videos, and knowledge documents must not disappear after deployment operations.
- Customers, because broken public images or missing AI knowledge damage trust.
- Ayoub during pilots, because local-only production upload storage creates avoidable operational and reputational risk.

## Business Value

This prevents a real pilot from launching with fragile upload persistence. It is better to fail configuration loudly than to sell a system that can lose restaurant media and AI source documents.

## Exact Scope

Implement a small hard production blocker:

- Add backend configuration validation that rejects `APP_ENV=production` with `STORAGE_PROVIDER=local`.
- Keep `STORAGE_PROVIDER=local` allowed for development/test/local demo environments.
- Keep unsupported providers rejected everywhere until a real provider is implemented.
- Add or update backend tests proving:
  - local storage is allowed outside production;
  - production rejects local storage with a clear error;
  - unsupported storage providers are still rejected.
- Update docs/env text minimally so operators understand:
  - local upload storage is local/demo only;
  - production cannot safely use `STORAGE_PROVIDER=local`;
  - a durable object storage/provider implementation is required before production upload use.

Likely files:

- `backend/app/core/config.py`
- `backend/tests/test_config_validation.py`
- `.env.example`
- `README.md`
- `docs/PRODUCTION_READINESS.md`
- `ai-cto/IMPLEMENTATION_REPORT.md`
- `ai-cto/RUN_STATE.json`

## Acceptance Criteria

- `collect_configuration_issues()` returns an error for `APP_ENV=production` with `STORAGE_PROVIDER=local`.
- The storage error message is clear enough to tell an operator that durable production storage is not implemented/configured.
- Development/test configs with `STORAGE_PROVIDER=local` remain valid apart from unrelated warnings such as missing OpenAI keys.
- Unknown storage providers remain rejected.
- No upload route, frontend UI, database schema, Alembic migration, auth, ordering, reservation, notification, pricing, legal, domain, DNS, or deployment behavior is otherwise changed.

## Tests Required

Run focused backend tests:

```powershell
cd backend
python -m pytest tests/test_config_validation.py tests/test_storage.py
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

- Do not add a fake or placeholder object storage implementation.
- Do not add new storage dependencies.
- Do not change upload routes or payloads.
- Do not remove local demo upload support.
- Do not change database schema or migrations.
- Do not touch frontend/admin UI, public website, auth, order/reservation behavior, notifications, pricing, legal pages, domains, DNS, secrets, or customer communication.
- Do not merge into `main` or `ai-production-saas-upgrade`.
- Do not deploy or force-push.

## Risks

- Production deployments using `APP_ENV=production` will fail until durable upload storage is implemented. This is intentional for safety.
- Local developers who accidentally set `APP_ENV=production` will see a stricter validation error and must switch back to development or implement/configure production storage.
- Documentation must be clear that this is a protective blocker, not a finished production storage solution.

## Completion Evidence

Codex must provide:

- files changed;
- exact storage validation rules after the change;
- tests added/updated;
- validation command results;
- final git status;
- implementation commit hash;
- confirmation that the task branch was integrated into `autonomous-integration` only after CTO approval;
- note that no merge to `main` or `ai-production-saas-upgrade`, deployment, force-push, destructive operation, or founder-only action occurred.
