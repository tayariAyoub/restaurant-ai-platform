# Implementation Report

Task: `RAI-017` - Add a production Content Security Policy for the Next.js frontend.

Branch: `autonomous/rai-017-production-csp`.

Implementation status: `READY_FOR_REVIEW`.

## Summary

Added a production-only frontend Content Security Policy through Next.js `headers()` and a testable CSP builder. The policy covers public and admin pages, keeps browser API calls same-origin, allows the current explicit demo/font origins, rejects wildcard configured sources, and does not allow production `unsafe-eval`.

The current policy intentionally includes `unsafe-inline` for scripts and styles. This is documented as known CSP debt because the existing app uses Next.js static/standalone output, inline JSON-LD scripts, React style attributes, and theme component style tags. A nonce-based policy would require a separate rendering/middleware architecture task.

## Files Changed

- `.env.example`
- `README.md`
- `docker-compose.yml`
- `docs/PRODUCTION_READINESS.md`
- `frontend/Dockerfile`
- `frontend/e2e/security-csp.spec.ts`
- `frontend/lib/csp.ts`
- `frontend/lib/csp.test.ts`
- `frontend/next.config.ts`
- `frontend/vitest.config.ts`
- `ai-cto/IMPLEMENTATION_REPORT.md`
- `ai-cto/RUN_STATE.json`

## CSP Behavior

Production frontend builds now set:

- `default-src 'self'`
- `base-uri 'self'`
- `object-src 'none'`
- `frame-ancestors 'none'`
- `frame-src 'none'`
- `form-action 'self'`
- `script-src 'self' 'unsafe-inline'`
- `style-src 'self' 'unsafe-inline' https://fonts.googleapis.com`
- `img-src 'self' data: blob: https://images.unsplash.com`
- `font-src 'self' data: https://fonts.gstatic.com`
- `media-src 'self' data: blob:`
- `connect-src 'self'`
- `worker-src 'self' blob:`
- `manifest-src 'self'`

`upgrade-insecure-requests` is added only when `NEXT_PUBLIC_SITE_URL` is an HTTPS URL so local production smoke tests over `http://127.0.0.1` do not break.

Extra deployment-specific trusted origins can be configured with:

- `CSP_IMAGE_SRC`
- `CSP_MEDIA_SRC`
- `CSP_FONT_SRC`
- `CSP_STYLE_SRC`
- `CSP_CONNECT_SRC`

Configured sources are split on commas or whitespace, normalized to explicit HTTPS origins, de-duplicated, and rejected if they contain `*`, `unsafe-eval`, configured inline allowances, invalid origins, or non-HTTPS origins.

## Tests Added Or Updated

- `frontend/lib/csp.test.ts`
  - verifies core directives;
  - verifies configured external origins are normalized and de-duplicated;
  - verifies wildcard, HTTP, and `unsafe-eval` configured sources are rejected;
  - verifies CSP is production-only;
  - verifies HTTPS site URLs add `upgrade-insecure-requests`.
- `frontend/e2e/security-csp.spec.ts`
  - verifies CSP headers on Bella Napoli public pages;
  - verifies Wise & Ayo Google Fonts and Unsplash sources work without CSP console violations;
  - verifies admin login/dashboard smoke flow still works under CSP.
- `frontend/vitest.config.ts`
  - raises per-test timeout from the Vitest default to `15_000` ms after full-suite execution exposed existing heavy UI tests timing out under parallel load. No tests were skipped or weakened; the same files passed individually and the final full suite passed.

## Validation Results

Focused CSP unit test:

```powershell
cd frontend
pnpm.cmd exec vitest run lib/csp.test.ts
```

Result: passed, `1` file, `5` tests.

Frontend lint:

```powershell
cd frontend
pnpm.cmd lint
```

Result: passed, `0 errors`, `71 warnings`.

Full frontend tests:

```powershell
cd frontend
pnpm.cmd test
```

Result after the Vitest timeout reliability adjustment: passed, `28` files, `163` tests.

TypeScript:

```powershell
cd frontend
pnpm.cmd exec tsc --noEmit
```

Result: passed.

Production build:

```powershell
cd frontend
pnpm.cmd build
```

Result: passed on Next.js `16.2.9`; production build compiled, TypeScript completed, and `16/16` static pages generated.

Browser smoke:

```powershell
cd frontend
pnpm.cmd e2e
```

Result: passed, `9` Chromium tests.

Docker Compose config:

```powershell
docker compose config
```

Result: passed; frontend build args and runtime env include the CSP source variables.

Backend tests:

```powershell
cd backend
python -m pytest
```

Result: passed, `215 passed`, `994 warnings`.

Final checks:

```powershell
git diff --check
python -m json.tool ai-cto/RUN_STATE.json
```

Result: both passed.

## Notes And Non-Changes

- No backend application behavior changed.
- No authentication or authorization behavior changed.
- No tenant-isolation logic changed.
- No database schema or Alembic migration changed.
- No production secrets, legal facts, pricing, billing, deployment, protected branch merge, force-push, or customer communication occurred.
- Real production S3/CDN origins still require operator configuration through the new CSP env variables and live infrastructure verification.
