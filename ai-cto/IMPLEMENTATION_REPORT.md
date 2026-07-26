# Implementation Report

Task: RAI-013 - Add S3-compatible durable upload storage

Branch: `autonomous/rai-013-s3-upload-storage`

Engineer: Codex

Attempt: 1

Date: 2026-07-26

## Summary

Added an S3-compatible backend storage provider behind `STORAGE_PROVIDER=s3` while preserving local filesystem storage as the development/demo default. Production continues to reject `STORAGE_PROVIDER=local`, but can now pass configuration validation with a correctly configured S3-compatible bucket and public asset base URL.

No upload API routes, database schema, frontend UI, admin dashboard UI, or payload shapes were changed.

## Files Changed

- `.env.example`
- `README.md`
- `ai-cto/CURRENT_TASK.md`
- `ai-cto/IMPLEMENTATION_REPORT.md`
- `ai-cto/RUN_STATE.json`
- `backend/app/core/config.py`
- `backend/app/services/storage.py`
- `backend/requirements.txt`
- `backend/tests/test_config_validation.py`
- `backend/tests/test_storage.py`
- `docker-compose.yml`
- `docs/PRODUCTION_READINESS.md`

## Config Variables Added

Backend settings now include:

- `S3_BUCKET`
- `S3_REGION`
- `S3_ENDPOINT_URL`
- `S3_PUBLIC_BASE_URL`
- `S3_KEY_PREFIX`
- `S3_ACCESS_KEY_ID`
- `S3_SECRET_ACCESS_KEY`

Validation behavior:

- `STORAGE_PROVIDER=local` remains allowed outside production.
- `STORAGE_PROVIDER=local` remains rejected in production.
- `STORAGE_PROVIDER=s3` is accepted when `S3_BUCKET` and `S3_REGION` are present.
- Production `STORAGE_PROVIDER=s3` also requires `S3_PUBLIC_BASE_URL` so restaurant asset URLs are browser-usable.
- `S3_ACCESS_KEY_ID` and `S3_SECRET_ACCESS_KEY` must be configured together, or both omitted for runtime-provided credentials.
- `S3_ENDPOINT_URL` and `S3_PUBLIC_BASE_URL` must be valid `http(s)` URLs without query strings or fragments when provided.

## Storage Provider Behavior

`backend/app/services/storage.py` now has a provider abstraction used by the existing `StorageService`:

- `LocalStorageProvider` keeps the existing `/uploads/...` filesystem behavior.
- `S3StorageProvider` writes validated upload bytes through a boto3 S3 client.
- `get_storage_service()` selects `local` or `s3` based on `settings.storage_provider`.
- `boto3==1.43.56` was added to backend requirements.

Upload validation remains in `StorageService` before provider save:

- images still validate content type, extension, dangerous extensions, and 8 MB limit;
- videos still validate MP4 type, extension, dangerous extensions, and 5 MB limit;
- documents still validate dangerous extensions and 10 MB limit.

## S3 Key And URL Strategy

S3 object keys use this structure:

```text
{S3_KEY_PREFIX}/{restaurant_id}/{optional_folder}/{safe_filename}
```

Examples:

- image: `uploads/7/<uuid>.png`
- video: `uploads/7/videos/<uuid>.mp4`
- document: `uploads/7/documents/<uuid>-allergy-policy.txt`

`S3_KEY_PREFIX` is sanitized segment-by-segment and defaults to `uploads`.

Public URL behavior:

- if `S3_PUBLIC_BASE_URL` is set, URLs are `{S3_PUBLIC_BASE_URL}/{quoted_key}`;
- otherwise, if `S3_ENDPOINT_URL` is set, URLs are `{S3_ENDPOINT_URL}/{S3_BUCKET}/{quoted_key}`;
- otherwise, URLs default to `https://{S3_BUCKET}.s3.{S3_REGION}.amazonaws.com/{quoted_key}`.

Production requires `S3_PUBLIC_BASE_URL` to avoid silently generating non-browser-usable URLs for real restaurant assets.

## S3 Deletion Behavior

`S3StorageProvider.delete_url(...)` deletes only when:

- the URL starts with the configured public base URL; and
- the derived key is under the configured S3 key prefix.

Foreign URLs and same-host URLs outside the upload prefix are ignored. This keeps parity with local deletion behavior while avoiding deletes derived from arbitrary untrusted URLs.

## Tests Added Or Updated

`backend/tests/test_storage.py` now covers:

- local storage behavior remains intact;
- S3 image upload writes to a safe tenant/restaurant key and returns a public URL;
- S3 document upload uses the `documents` folder and guessed text content type;
- S3 delete ignores foreign or out-of-prefix URLs and deletes generated provider URLs;
- endpoint-based public base URL fallback;
- `get_storage_service()` can build an S3-backed service without contacting the network by injecting a fake client.

`backend/tests/test_config_validation.py` now covers:

- unknown storage providers are rejected;
- S3 requires bucket and region;
- configured S3 is allowed;
- S3 credential pair validation;
- production accepts configured S3 storage;
- production S3 requires `S3_PUBLIC_BASE_URL`;
- S3 URL settings must be valid HTTP URLs.

All S3 tests use a fake client and do not contact a real network service.

## Dependency Changes

Added:

```text
boto3==1.43.56
```

Local validation installed the exact pin:

```powershell
cd backend
python -m pip install boto3==1.43.56
python -c "import boto3; print(boto3.__version__)"
```

Result: installed successfully; import reported `1.43.56`.

## Documentation And Env Changes

`.env.example` now lists S3 variables as empty placeholders.

`docker-compose.yml` forwards S3 variables to the backend container.

`README.md` and `docs/PRODUCTION_READINESS.md` now document:

- local storage is development/demo only;
- production should use `STORAGE_PROVIDER=s3`;
- `S3_PUBLIC_BASE_URL` must be a browser-readable bucket/CDN base URL;
- bucket policy, CORS, credentials/runtime identity, backups, and lifecycle setup remain operator responsibilities.

No real credentials were added.

## Validation

Focused backend tests:

```powershell
cd backend
python -m pytest tests/test_storage.py tests/test_config_validation.py
```

Result: passed, `48 passed`.

Full backend suite:

```powershell
cd backend
python -m pytest
```

Result: passed, `210 passed`, `933 warnings`.

Frontend tests/build:

Not run. RAI-013 changed backend storage/config/tests, backend requirements, docs, and environment forwarding only. No frontend files changed.

Final housekeeping:

```powershell
git diff --check
python -m json.tool ai-cto/RUN_STATE.json
```

Result: passed. Git emitted line-ending normalization warnings for `.env.example` and `backend/requirements.txt`, but no whitespace errors.

## Deferred Risks

- No real bucket was contacted in this task.
- Production still needs operator-provided bucket policy, CORS, credentials or runtime identity, CDN/public base URL, backups, lifecycle rules, and live upload verification.
- Uploaded knowledge documents remain stored as objects if `STORAGE_PROVIDER=s3`, matching current local upload behavior, but private document access control should be revisited before broader production use.
- Signed uploads, image transformations, CDN invalidation, malware scanning, and per-tenant storage quotas are not implemented.

## Founder-Only And Safety Confirmation

- No paid external infrastructure was used.
- No real S3 credentials were created or stored.
- No database schema was changed.
- No production deployment was performed.
- No merge into `main` or `ai-production-saas-upgrade` was performed.
- No force-push was performed.

## Implementation Commit

This report is included in the implementation commit for RAI-013. The final commit hash will be recorded after commit and CTO review.
