# RestaurantAI Release Readiness Audit

Task: `RAI-018`

Audit date: 2026-07-26

Audited branch: `autonomous/rai-018-pilot-readiness-reaudit`

Base branch: `autonomous-integration`

Base commit when audit began: `d5bddc0` - `Approve production frontend CSP`

## 1. Executive Summary

RestaurantAI is significantly stronger than at the RAI-010 audit. The old broken frontend lint blocker is closed, the Docker demo path has been live-verified, durable S3-compatible storage code exists behind production-safe configuration, browser smoke coverage exists, owner notification test email exists, Alembic drift checks are less noisy, and production frontend CSP is now implemented and tested.

All current local quality gates passed during this audit:

- backend pytest;
- frontend lint;
- frontend unit tests;
- standalone TypeScript;
- frontend production build;
- Playwright browser smoke;
- Docker Compose configuration rendering;
- CTO JSON and diff hygiene checks.

The product is ready for a founder-led local/private demo if Ayoub controls the environment, uses the demo `.env` path, and manually verifies SMTP/admin login before showing it.

The product is still not ready for a real hosted restaurant pilot that accepts public real-customer traffic. The decisive remaining blockers are not ordinary coding tasks: real operator legal content, real production S3/CDN/bucket configuration and verification, and real pilot environment ownership are founder/operator inputs.

## 2. Final Readiness Verdict

Overall product verdict: `NOT_READY_FOR_PILOT`

More precise verdicts:

| Scenario | Verdict | Reason |
| --- | --- | --- |
| Founder-led local/private demo | `READY_WITH_PRECHECKS` | Docker demo path has been verified, local demo settings exist, and validation gates pass. Ayoub must precheck admin login, SMTP test email if used, and demo content before showing it. |
| Controlled hosted private pilot with one real restaurant | `NOT_READY` | Requires real operator legal content, production S3/CDN/bucket setup, real environment/secrets, and infrastructure verification that cannot be completed autonomously without founder/operator input. |
| Broader public production launch | `NOT_READY` | Needs legal/operator approval, production infrastructure, monitoring/backups/runbooks, stronger operational evidence, and more live full-stack coverage. |

No critical/high autonomous technical blocker was found in this audit. Do not start RAI-019 automatically unless Ayoub supplies the founder/operator inputs or asks for a specific next autonomous medium-risk hardening task.

## 3. Current System State

- Git base: RAI-001 through RAI-017 are present on `autonomous-integration`.
- Frontend: Next.js `16.2.9`, React `19.2.7`, TypeScript, Tailwind CSS, ESLint, Vitest, Playwright.
- Backend: FastAPI, SQLAlchemy, Alembic, PostgreSQL/pgvector, pytest.
- CI workflow runs backend tests and frontend lint/test/build/e2e for `main`, `ai-production-saas-upgrade`, and pull requests. Autonomous branch pushes rely on local validation unless opened as a pull request.
- No production deployment, protected branch merge, force-push, secret exposure, customer contact, or destructive database operation occurred during this audit.

## 4. Validation Evidence

Repository and CTO checks:

```powershell
git status --short --branch
git log --oneline -20
python -m json.tool ai-cto\RUN_STATE.json
```

Result: branch was `autonomous/rai-018-pilot-readiness-reaudit`; run state parsed successfully after entering `ENGINEERING`.

Frontend:

```powershell
cd frontend
pnpm.cmd lint
pnpm.cmd test
pnpm.cmd exec tsc --noEmit
pnpm.cmd build
pnpm.cmd e2e
```

Results:

- `pnpm.cmd lint`: passed, `0 errors`, `71 warnings`.
- `pnpm.cmd test`: passed, `28` files, `163` tests.
- `pnpm.cmd exec tsc --noEmit`: passed.
- `pnpm.cmd build`: passed on Next.js `16.2.9`; `16/16` static pages generated.
- `pnpm.cmd e2e`: passed, `9` Chromium tests in `27.6s`.

Backend:

```powershell
cd backend
python -m pytest
```

Result: passed, `215 passed`, `994 warnings`.

Operational:

```powershell
docker compose config
```

Result: passed; configuration renders with safe fallback demo values and frontend CSP source variables.

Final checks to run before commit:

```powershell
git diff --check
python -m json.tool ai-cto\RUN_STATE.json
```

Expected result: must pass before RAI-018 is committed.

## 5. Core Flow Matrix

| Flow | Current evidence | Status |
| --- | --- | --- |
| Public restaurant website | Route/component tests, backend smoke, Playwright public page/menu/legal/mobile smoke | Works for demo and tested paths |
| Wise & Ayo premium demo | Component tests and Playwright CSP smoke cover rendering/font/image compatibility; RAI-001 connected reservations to API | Works for demo and tested path |
| Mobile visitor experience | Mobile quick-action Playwright smoke passes | Demo-ready |
| Menu display | Component tests, route tests, backend smoke | Works for tested paths |
| Public reservation/contact | Backend validation tests, backend smoke, component tests, Wise & Ayo API submission tests | Works for tested paths |
| Public pickup order | Backend smoke creates order, tracking, owner visibility | Works at API smoke level |
| Public delivery order | Backend service-setting/address tests exist | Backend path tested, not browser-smoked |
| Admin login | Auth tests, cookie tests, Playwright login/error/dashboard smoke | Works for tested paths |
| Owner dashboard | Backend admin tests, frontend dashboard tests, notification health/test-email UI tests | Works for tested paths |
| Menu/admin workflows | Admin component tests cover menu builder and visual builder | Partially tested |
| Uploads | Local storage tests and S3-compatible provider tests pass | Code-ready, real production bucket not verified |
| Notifications | Public notifications, dashboard health, and owner test-email action are tested | Code-ready, real SMTP deliverability still operator-verified |
| AI chat | Backend service and config handling exist; OpenAI key can be absent safely | Conditional on real OpenAI config |

## 6. Security And Privacy Findings

### RAI018-FOUNDER-HIGH-001 - Legal/operator pages are still placeholders

- Owner: founder/operator/legal.
- Evidence: `frontend/app/impressum/page.tsx` and `frontend/app/datenschutz/page.tsx` explicitly say content must be checked and adapted before public use.
- Impact: a German real-restaurant public pilot cannot rely on placeholder legal/operator identity or privacy content.
- Blocks local demo: no, if clearly treated as demo content.
- Blocks hosted real pilot: yes.
- Autonomous next task: no. This requires real operator data and legal approval.

### RAI018-FOUNDER-HIGH-002 - Real production S3/CDN environment is not live-verified

- Owner: founder/operator/infrastructure.
- Evidence: RAI-013 added S3-compatible storage code and mocked tests; docs require `STORAGE_PROVIDER=s3`, bucket, region, public base URL, credentials/runtime identity, bucket policy/CORS, backups, lifecycle rules, and `CSP_IMAGE_SRC`/`CSP_MEDIA_SRC` when using external asset hosts.
- Impact: hosted restaurant uploads cannot be trusted until real object storage is configured and tested.
- Blocks local demo: no.
- Blocks hosted real pilot with uploads: yes.
- Autonomous next task: no without credentials/bucket/public origin.

### RAI018-MEDIUM-001 - Production CSP exists but still has inline allowances

- Owner: autonomous later, if higher blockers are resolved.
- Evidence: RAI-017 adds production CSP and tests, but documents `unsafe-inline` for scripts/styles because current Next.js output, JSON-LD, React style attributes, and theme style tags rely on inline execution.
- Impact: meaningful hardening exists, but this is not a nonce-based strict CSP.
- Blocks local demo: no.
- Blocks hosted first pilot: no, if accepted as documented debt.
- Recommended later task: nonce-based CSP architecture only when worth the rendering tradeoff.

### RAI018-MEDIUM-002 - Cookie admin CSRF is Origin/Referer based, not token based

- Owner: autonomous later.
- Evidence: RAI-008 added Origin/Referer protection for unsafe cookie-auth admin mutations.
- Impact: good practical hardening, but not a full synchronizer-token CSRF implementation.
- Blocks local demo: no.
- Blocks hosted first pilot: no if deployment preserves Origin/Referer and uses HTTPS secure cookies.

### RAI018-MEDIUM-003 - Rate limiting is still in-process

- Owner: autonomous later, infrastructure-dependent if Redis is chosen.
- Evidence: backend rate limiting is implemented and tested in process memory.
- Impact: acceptable for a single small controlled deployment, inconsistent under multi-instance traffic.
- Blocks local demo: no.
- Blocks first small pilot: no for single-instance controlled pilot.

## 7. Data, Storage, And Migration Findings

### Closed since RAI-010

- Durable storage code now exists: `STORAGE_PROVIDER=s3` is supported and production rejects `local`.
- SQLite pgvector Alembic drift false positive is fixed narrowly by RAI-016.
- Backend migration tests pass, including Alembic upgrade/check coverage.

### Remaining

- Real PostgreSQL-backed migration rehearsal is still not proven against an actual pilot database.
- Backup/restore and migration rollback drills are documented as needed but not practiced in a real environment.
- Reservation `requested_at` remains a loose string; RAI-007 validates/bounds it but did not migrate to normalized date/time fields.

These are not critical autonomous blockers for a founder-led demo. They matter before accepting real unsupervised traffic at scale.

## 8. Infrastructure And Deployment Findings

### Closed since RAI-010

- The Docker demo startup path was live-verified in RAI-012.
- Docker Compose config renders successfully in RAI-018.
- Frontend Dockerfile uses pnpm and passes CSP source build args.
- Demo fallback is explicit opt-in through `NEXT_PUBLIC_DEMO_FALLBACK=true`.
- Demo credentials are gated and demo seeding is explicit.

### Remaining

- No production deployment has been executed.
- No real domain/DNS/TLS/sender-domain setup has been verified.
- No real S3/CDN CORS/bucket policy/public base URL has been verified.
- No production monitoring, alerting, or incident process is implemented.
- CI does not run automatically on autonomous branch pushes unless a PR is created; local validation is currently the evidence source for autonomous branches.

## 9. UX, Mobile, And Accessibility Findings

Strengths:

- Public demo pages have premium visual direction and browser smoke coverage.
- Mobile quick-action bar is covered by Playwright.
- Legal footer routes exist and are not broken.
- Admin login and dashboard smoke paths work.

Remaining:

- No dedicated automated accessibility scan exists.
- Admin first-run owner guidance could be more actionable.
- Lint still reports `71` warnings, mostly image optimization, unused variables, set-state-in-effect, and exhaustive-deps.
- Some copy/encoding polish remains from earlier audit evidence.

These are not high blockers for a founder-led demo, but they affect polish and confidence.

## 10. Current Blocker Ranking

### Blocks Real Hosted Pilot

1. Legal/operator content approval.
   - Owner: Ayoub/operator/legal.
   - Autonomous: no.
2. Real S3/CDN/bucket/CORS/public asset verification.
   - Owner: Ayoub/operator/infrastructure.
   - Autonomous: no without credentials and public origin.
3. Real production environment preflight: secrets, HTTPS, SMTP recipient, admin credentials, database migration run, backup plan, rollback/support plan.
   - Owner: Ayoub/operator.
   - Autonomous: partially, but only after real environment values exist.

### Does Not Block Founder-Led Local Demo

4. Inline CSP debt.
5. In-memory rate limiting.
6. No live full-stack browser E2E against a real backend.
7. No persisted notification delivery audit trail.
8. Backup/restore drill not practiced.
9. Admin onboarding/actionability improvements.
10. Copy/accessibility/lint warning polish.

## 11. Conditions For A Safe Founder-Led Demo

Before outreach/demo, Ayoub should:

1. Use the verified Docker/local demo path or another known-good local setup.
2. Confirm admin login works immediately before the demo.
3. Confirm the target demo restaurant page loads on desktop and mobile.
4. Confirm reservation/order examples appear in admin if showing those flows.
5. Use the dashboard test-email action if email notifications are part of the story.
6. Avoid presenting placeholder Impressum/Datenschutz pages as final legal compliance.
7. Avoid promising hosted production uploads until the real S3/CDN setup is verified.
8. Avoid promising unattended pilot operation without a manual support plan.

## 12. Recommendation

Start outreach for founder-led demos, not for an unsupervised hosted pilot.

The product is now strong enough to show controlled demos to restaurant owners if Ayoub frames it honestly as a near-pilot product and controls the environment. It is not yet ready to accept a real restaurant's public traffic without founder/operator legal and infrastructure preparation.

No RAI-019 autonomous task should start automatically from this audit because the remaining high blockers require founder/operator inputs. The next useful autonomous work after founder inputs would be one of:

- verify the real S3/CDN environment;
- create a pilot environment preflight checklist and run it against real values;
- add live full-stack browser E2E against the pilot environment;
- reduce targeted lint/accessibility issues after readiness inputs are unblocked.

## 13. Changes Since RAI-010

Closed or improved:

- RAI-011 restored frontend lint.
- RAI-012 verified Docker demo startup.
- RAI-013 added S3-compatible upload storage.
- RAI-014 added browser E2E smoke.
- RAI-015 added owner-visible notification test email.
- RAI-016 fixed pgvector SQLite drift noise.
- RAI-017 added production frontend CSP.

Still open:

- legal/operator approval;
- real production S3/CDN verification;
- real environment preflight and operational runbook practice;
- live full-stack browser testing against a real pilot environment;
- production monitoring/backup/incident process;
- polish/accessibility/lint warning backlog.

## 14. Audit Conclusion

RAI-018 finds no new critical/high autonomous technical blocker. RestaurantAI should not continue automatic coding into RAI-019 without Ayoub input because the highest remaining blockers are founder/operator-owned.
