# RestaurantAI Production Readiness

This guide documents the minimum foundation required before real restaurant pilots.

## Local Setup

Install:

- Git
- Docker Desktop
- Node.js 22
- pnpm 11
- Python 3.12

Recommended quick checks:

```powershell
git --version
docker --version
docker compose version
node --version
pnpm.cmd --version
py -3.12 --version
```

Install and validate the frontend:

```powershell
cd frontend
pnpm.cmd install
pnpm.cmd test
pnpm.cmd build
```

Install and validate the backend:

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest
```

## Docker Setup

For a local full-stack demo:

```powershell
Copy-Item .env.example .env
docker compose up --build
```

Open:

- Public restaurant site: `http://localhost:3000/restaurants/bella-napoli`
- Admin login: `http://localhost:3000/admin/login`
- FastAPI docs: `http://localhost:8000/docs`

Stop the stack:

```powershell
docker compose down
```

Remove local database and upload volumes:

```powershell
docker compose down -v
```

## Required Environment Variables

The backend requires these values:

| Variable | Required | Notes |
| --- | --- | --- |
| `APP_ENV` | Yes | Use `development`, `test`, or `production`. Production enables stricter safety checks. |
| `LOG_LEVEL` | Yes | Use `DEBUG`, `INFO`, `WARNING`, `ERROR`, or `CRITICAL`. Default is `INFO`. |
| `DATABASE_URL` | Yes | SQLAlchemy database URL. Docker uses PostgreSQL with pgvector. |
| `JWT_SECRET` | Yes | Must be long, random, and private. Never use the local demo value in production. |
| `ADMIN_PASSWORD` | Demo seed only | Initial super-admin password when `SEED_DEMO_DATA=true`. Do not use demo values in production. |
| `DEMO_OWNER_PASSWORD` | Demo seed only | Initial demo owner password when `SEED_DEMO_DATA=true`. Do not use demo values in production. |
| `SEED_DEMO_DATA` | Local only | Keep `true` only for local/private demos. Set `false` or leave unset in production. |
| `FRONTEND_ORIGIN` | Yes | Preferred CORS origin, for example `https://your-domain.com`. Do not use `*` in production. |
| `FRONTEND_URL` | Compatible fallback | Existing deployments can keep using this, but `FRONTEND_ORIGIN` is preferred for new production config. |
| `STORAGE_PROVIDER` | Yes | Use `s3` for production durable upload storage. `local` is development/demo only and is rejected in production. |
| `S3_BUCKET` | When `STORAGE_PROVIDER=s3` | S3-compatible bucket for restaurant uploads. |
| `S3_REGION` | When `STORAGE_PROVIDER=s3` | Region used by the S3 client. |
| `S3_ENDPOINT_URL` | Optional | Custom S3-compatible endpoint such as MinIO or managed object storage. Leave empty for AWS S3 defaults. |
| `S3_PUBLIC_BASE_URL` | Production with `s3` | Public browser-readable bucket/CDN base URL used in restaurant image/video URLs. |
| `S3_KEY_PREFIX` | Optional | Object key prefix for uploads; defaults to `uploads`. |
| `S3_ACCESS_KEY_ID` / `S3_SECRET_ACCESS_KEY` | Optional | Configure both together for explicit credentials, or omit both when the runtime provides credentials. |
| `AUTO_MIGRATE_ON_STARTUP` | Local only | Explicit local/demo compatibility bridge. Keep unset or `false` in production and run Alembic explicitly. |

Frontend/public URL variables:

| Variable | Required | Notes |
| --- | --- | --- |
| `NEXT_PUBLIC_SITE_URL` | Yes for production SEO | Public canonical site URL, for example `https://your-domain.com`. |
| `NEXT_PUBLIC_SHOW_DEMO_CREDENTIALS` | Local only | Shows demo credential helpers on the admin login page. Keep unset or `false` in production. |
| `NEXT_PUBLIC_AUTH_COOKIE_ENABLED` | Recommended when cookie auth is enabled | Set to `true` in the frontend build when backend `AUTH_COOKIE_ENABLED=true`; this keeps admin sessions on HttpOnly cookies instead of localStorage bearer tokens. |
| `BACKEND_INTERNAL_URL` | Yes in Docker | Internal URL used by Next.js rewrites, usually `http://backend:8000`. |
| `CSP_IMAGE_SRC` | Optional | Extra trusted HTTPS image origins for the frontend production Content Security Policy, for example the public S3/CDN origin. Use explicit origins only. |
| `CSP_MEDIA_SRC` | Optional | Extra trusted HTTPS media origins for the frontend production Content Security Policy. Use explicit origins only. |
| `CSP_FONT_SRC` | Optional | Extra trusted HTTPS font origins for the frontend production Content Security Policy. Use explicit origins only. |
| `CSP_STYLE_SRC` | Optional | Extra trusted HTTPS stylesheet origins for the frontend production Content Security Policy. Use explicit origins only. |
| `CSP_CONNECT_SRC` | Optional | Extra trusted HTTPS browser API origins for the frontend production Content Security Policy. Same-origin `/api` works without this. |

Optional but recommended:

| Variable | Purpose |
| --- | --- |
| `OPENAI_API_KEY` | Enables AI chat and embeddings. Missing key is allowed locally, but public chat shows a temporary unavailable message. |
| `OPENAI_CHAT_MODEL` | Chat model, default `gpt-4.1-mini`. |
| `OPENAI_EMBEDDING_MODEL` | Embedding model, default `text-embedding-3-small`. |
| `RATE_LIMIT_CHAT_PER_MINUTE` | Chat abuse protection, default `10`. |
| `RATE_LIMIT_PUBLIC_PER_MINUTE` | General public API limit, default `100`. |
| `RATE_LIMIT_AUTH_PER_MINUTE` | Login attempt protection, default `10`. |
| `SMTP_HOST` | SMTP host for order and reservation notification emails. Leave empty to disable email notifications safely. |
| `SMTP_PORT` | SMTP port, usually `587` with STARTTLS or `465` with SSL. |
| `SMTP_USERNAME` | SMTP username, if required by the provider. |
| `SMTP_PASSWORD` | SMTP password, if required by the provider. |
| `SMTP_FROM_EMAIL` | Sender address for notification emails. |
| `SMTP_USE_TLS` | Use STARTTLS for non-465 SMTP connections. |
| `NOTIFICATION_TO_EMAIL` | Operator recipient for new public order and reservation notifications. |
| `ADMIN_BASE_URL` | Optional admin base URL included in notification emails. |
| `AUTH_COOKIE_ENABLED` | Optional HttpOnly cookie admin session support. Bearer auth still works for compatibility. |
| `AUTH_COOKIE_SECURE` | Must be `true` if cookie auth is enabled in production. |
| `AUTH_COOKIE_SAMESITE` | Use `lax` or `strict` unless a cross-site deployment explicitly requires `none` with secure cookies. |

Order and reservation creation must not depend on email delivery. If notification settings are incomplete or SMTP fails, RestaurantAI logs the issue and keeps the customer request successful. After configuring SMTP, use the admin dashboard email-alert panel to send a test email before accepting real customer requests.

For production admin sessions, set both backend `AUTH_COOKIE_ENABLED=true` and frontend `NEXT_PUBLIC_AUTH_COOKIE_ENABLED=true` before building the frontend. The backend cookie must be `Secure` behind HTTPS.

## CORS Configuration

Local development should use:

```text
FRONTEND_ORIGIN=http://localhost:3000
```

Production should use one explicit HTTPS origin:

```text
FRONTEND_ORIGIN=https://your-domain.com
```

Security rules:

- Do not use `FRONTEND_ORIGIN=*` in production.
- Do not include a path, query string, or fragment.
- Do not point production CORS at `localhost`.
- Keep `FRONTEND_URL` only as a compatibility fallback for older environments.

## Security Headers

The backend adds safe API security headers on every response:

- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Referrer-Policy: no-referrer`
- `Permissions-Policy: camera=(), microphone=(), geolocation=()`
- `X-Permitted-Cross-Domain-Policies: none`

In production, the backend also adds:

- `Strict-Transport-Security: max-age=31536000; includeSubDomains`

The frontend adds a production `Content-Security-Policy` header through Next.js. Development mode does not add this production policy so local Fast Refresh/Turbopack workflows stay usable.

Current frontend CSP behavior:

- keeps scripts, browser API calls, forms, frames, objects, manifests, workers, and base URLs same-origin unless explicitly listed;
- allows current demo images from `https://images.unsplash.com`;
- allows Google Fonts used by the Wise & Ayo theme through `https://fonts.googleapis.com` and `https://fonts.gstatic.com`;
- allows `data:` and `blob:` for current image/media/font usage;
- rejects configured wildcard sources and production `unsafe-eval`.

The current policy still includes `unsafe-inline` for scripts and styles because the existing Next.js/static output, JSON-LD snippets, and component style tags rely on inline script/style execution. Treat this as known CSP debt. Moving to nonce-based CSP would require a separate rendering and middleware architecture task.

For production S3/CDN uploads, set `CSP_IMAGE_SRC` and `CSP_MEDIA_SRC` to the public asset origin, for example `https://cdn.example.com`. Use explicit HTTPS origins only; wildcard and HTTP sources are rejected.

## Auth and Rate Limiting

Production validation rejects weak/default JWT secrets, unsupported JWT algorithms, unsafe cookie settings, SQLite production databases, and automatic startup schema mutation.

Current rate-limited buckets:

- public AI chat
- public reservations
- public orders
- general public API
- auth login

## OpenAI Setup

Never commit an OpenAI API key.

1. Copy `.env.example` to `.env`.
2. Add the key locally:

   ```text
   OPENAI_API_KEY=your-private-key-here
   ```

3. Restart the backend or Docker stack:

   ```powershell
   docker compose up --build
   ```

Expected behavior:

- If the key exists, backend startup logs say AI chat and embeddings are enabled.
- If the key is missing, backend startup logs a clear warning.
- Public customers never see technical API-key setup messages.

## GitHub Actions CI

The CI workflow runs on Pull Requests and protected branch pushes.

Checks:

- `frontend`: `pnpm install --frozen-lockfile`, `pnpm test`, `pnpm build`
- `backend`: Python 3.12 dependency install, `python -m pytest`

Pull Requests should not be merged unless CI passes.

## Health Checks

RestaurantAI exposes three health endpoints:

| Endpoint | Purpose |
| --- | --- |
| `/health` | Backward-compatible liveness check. Returns `{"status": "ok"}`. |
| `/health/live` | Liveness check with application version. |
| `/health/ready` | Readiness check for database connectivity and Alembic migration state. |

Production load balancers should use `/health/ready` for readiness and `/health/live` for liveness.

`/health/ready` returns:

- `200` when the database is reachable and migration revision is current.
- `200` with `status: "warning"` in local legacy startup mode when the Alembic version table is missing.
- `503` when the database is unreachable or production migration state is missing/stale.

## Error Responses and Request IDs

API errors keep the existing FastAPI `detail` field for frontend compatibility and add a normalized `error` object:

```json
{
  "detail": "Restaurant not found",
  "error": {
    "code": "not_found",
    "message": "Restaurant not found",
    "status_code": 404,
    "request_id": "..."
  }
}
```

Every HTTP response includes `X-Request-ID`. Clients may send a safe `X-Request-ID`; otherwise the backend generates one. Request logs include method, path, status, duration, client IP, and request ID, but not request bodies or secrets.

## Database Migrations

RestaurantAI uses Alembic for production schema changes.

For a fresh database:

```powershell
cd backend
alembic upgrade head
```

For Docker:

```powershell
docker compose run --rm backend alembic upgrade head
```

For an existing MVP database that already has the current schema, back it up first and use:

```powershell
cd backend
alembic stamp head
```

Read [DATABASE_MIGRATIONS.md](DATABASE_MIGRATIONS.md) before changing SQLAlchemy models or running production schema updates.

## Common Errors

### `pnpm.ps1 cannot be loaded`

PowerShell execution policy can block the pnpm script shim. Use:

```powershell
pnpm.cmd build
pnpm.cmd test
```

### Docker frontend installs with npm

The frontend Dockerfile must use pnpm and `pnpm-lock.yaml`. If Docker output shows `npm install`, rebuild from the latest branch.

### Public AI chat is unavailable

Check:

- `.env` contains `OPENAI_API_KEY`
- The backend or Docker stack was restarted
- The key was not committed to Git

### Production startup fails on environment validation

When `APP_ENV=production`, RestaurantAI rejects unsafe defaults such as demo JWT secrets, demo passwords, unsupported storage providers, or insecure cookie settings. Replace the values in the deployment environment, not in source code.

### Production startup fails because `STORAGE_PROVIDER=local`

This is intentional. Restaurant images, loading videos, and AI knowledge documents are product data. Local filesystem upload storage is suitable for local demos but unsafe for production container replacement or multi-instance hosting.

For production, set `STORAGE_PROVIDER=s3` and configure a real S3-compatible bucket, region, public base URL, credentials or runtime identity, bucket policy/CORS, backups, and lifecycle rules before accepting real restaurant uploads. The application can write and delete objects, but the bucket/CDN access policy is still an operator responsibility.

### Backend tests fail on local Python

Use Python 3.12 or Docker. Very new Python versions may not have compatible wheels for all pinned dependencies.

### Docker database state is stale

For a clean local reset:

```powershell
docker compose down -v
docker compose up --build
```

This deletes local database and upload volumes.
