# CTO Review

Task: RAI-013 - Add S3-compatible durable upload storage

Branch: `autonomous/rai-013-s3-upload-storage`

Implementation commit reviewed: `62a730a`

Review date: 2026-07-26

Decision: `APPROVED`

Product readiness verdict after this task: `NOT_READY_FOR_PILOT`

## Review Evidence

- Inspected the committed diff against `autonomous-integration`.
- Confirmed the change is backend storage/config/tests plus environment/docs only.
- Confirmed no upload route paths, response models, database schema, frontend UI, admin dashboard UI, auth behavior, tenant-isolation checks, pricing, legal content, deployment, or production secrets changed.
- Confirmed no real S3 service or paid infrastructure was contacted.
- Confirmed no credentials were added to source.

## Code Review

- `backend/app/services/storage.py` now has a provider abstraction with `LocalStorageProvider` and `S3StorageProvider`.
- Existing upload validation still happens in `StorageService` before provider save, so image/video/document size, type, extension, and dangerous-extension checks remain in place.
- S3 keys are tenant/restaurant-scoped by path: `{S3_KEY_PREFIX}/{restaurant_id}/{optional_folder}/{safe_filename}`.
- S3 public URLs are generated from `S3_PUBLIC_BASE_URL`, endpoint-plus-bucket fallback, or AWS S3 URL fallback.
- Production config requires `S3_PUBLIC_BASE_URL`, which is the right conservative choice for browser-rendered restaurant assets.
- S3 deletion is scoped to URLs that start with the configured public base URL and resolve under the configured key prefix. Foreign URLs and same-host out-of-prefix URLs are ignored.
- `boto3==1.43.56` is pinned in backend requirements.

## Configuration Review

- `STORAGE_PROVIDER=local` remains default and allowed outside production.
- `STORAGE_PROVIDER=local` remains rejected in production.
- `STORAGE_PROVIDER=s3` is now accepted when `S3_BUCKET` and `S3_REGION` are configured.
- Production `STORAGE_PROVIDER=s3` requires `S3_PUBLIC_BASE_URL`.
- Explicit S3 credentials must be configured as a pair, while runtime-provided credentials remain possible.
- S3 endpoint/public URL settings are validated as `http(s)` URLs without query strings or fragments.
- `.env.example` contains only empty placeholders for S3 credentials.
- `docker-compose.yml` forwards S3 settings to the backend container.

## Validation Reviewed

Dependency validation:

- `python -m pip install boto3==1.43.56`: passed.
- `python -c "import boto3; print(boto3.__version__)"`: passed and reported `1.43.56`.

Focused backend tests:

- `python -m pytest tests/test_storage.py tests/test_config_validation.py`
- Passed: `48 passed`.

Full backend suite:

- `python -m pytest`
- Passed: `210 passed`, `933 warnings`.

Docker backend build:

- `docker build -t restaurantai-rai013-backend-smoke ./backend`
- Passed. Python 3.12 image installed `boto3==1.43.56` and built successfully.

Housekeeping:

- `git diff --check`: passed with only line-ending normalization warnings for `.env.example` and `backend/requirements.txt`.
- `python -m json.tool ai-cto/RUN_STATE.json`: passed.

Frontend:

- Standalone frontend tests/build were not required. No frontend files changed.

## Risk Review

This closes the code-level durable storage blocker, but it does not make a production pilot automatically ready. A real pilot still needs a real S3-compatible bucket, public asset base URL or CDN, bucket policy, CORS, credentials/runtime identity, backups, lifecycle rules, and live upload verification in the target environment.

Knowledge documents still follow the existing local-storage parity model: if uploads are configured for S3, document objects can be stored there. Private document access control, signed URLs, malware scanning, quotas, image optimization, and CDN invalidation remain future work.

The product remains `NOT_READY_FOR_PILOT` because legal/operator readiness, real environment setup, and browser-level end-to-end confidence remain unresolved.

## Follow-Up Required

- Integrate RAI-013 into `autonomous-integration`.
- Preserve the RAI-013 task branch for founder review.
- Do not merge into `main` or `ai-production-saas-upgrade`.
- Do not deploy.
- Next highest safe autonomous blocker: browser E2E smoke coverage for critical public/admin UI paths, unless founder/operator actions for legal or real S3 environment setup become available.
