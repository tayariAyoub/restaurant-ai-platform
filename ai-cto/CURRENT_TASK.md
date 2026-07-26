# Current CTO Task

## Task ID

`RAI-010`

## Title

Integrated release-readiness audit for a controlled first restaurant pilot.

## State

`READY_FOR_ENGINEERING`

## Audit Objective

Determine whether the complete RestaurantAI product on `autonomous-integration` is ready for a controlled first restaurant pilot. This is an audit and evidence task first. Do not add new features unless the audit identifies a concrete critical or high release blocker that is small, isolated, non-destructive, testable, and does not require founder approval or paid external infrastructure.

The final product readiness verdict must be exactly one of:

- `READY_FOR_PILOT`
- `READY_FOR_PILOT_WITH_CONDITIONS`
- `NOT_READY_FOR_PILOT`

The RAI-010 task decision is separate and may be `APPROVED` when the audit is complete and evidence-backed even if the product verdict is `NOT_READY_FOR_PILOT`.

## Release-Readiness Definition

RestaurantAI is ready for a controlled first pilot only when:

- core public customer flows work: restaurant site, menu, reservation/contact request, pickup order, and order tracking;
- core owner flows work: login, dashboard, restaurant ownership boundaries, menu management, reservations, orders, notification health, and supported restaurant settings;
- backend and frontend validation pass;
- migrations can initialize a clean database through Alembic without hidden production startup schema mutation;
- no unresolved critical security, tenant-isolation, data-loss, production-storage, validation, or auth blocker remains;
- remaining external dependencies or limitations are blocked, documented, and acceptable for a controlled pilot;
- legal/operator placeholders and production caveats are clearly identified as conditions rather than hidden guarantees.

## Systems And Flows To Inspect

- frontend architecture, public routes, admin routes, theme/demo data, loading/error states, mobile navigation, accessibility basics;
- backend architecture, models, schemas, API routers, services, tenant model, auth, CSRF, rate limiting, storage, notifications, migrations, startup behavior;
- CI workflow, Docker Compose, Dockerfiles, environment documentation, production readiness docs, legal placeholders, demo/mock-data fallbacks;
- customer flows: website, menu, reservation, contact, pickup order, tracking, success/error feedback;
- owner flows: login, dashboard, restaurant visibility, menu management, reservations, orders, customer requests, notification health, restaurant information updates.

## Required Commands

Repository/base:

```powershell
git fetch origin --prune
git status --short --branch
git rev-parse HEAD
git rev-parse origin/autonomous-integration
python -m json.tool ai-cto/RUN_STATE.json
```

Backend:

```powershell
cd backend
python -m pytest
python -m pytest tests/test_alembic_migrations.py -q
python -m pytest tests/test_auth_cookies.py tests/test_security_hardening.py tests/test_csrf_protection.py -q
python -m pytest tests/test_tenant_safety.py -q
python -m pytest tests/test_storage.py tests/test_config_validation.py -q
python -m pytest tests/test_admin_console.py tests/test_demo_smoke.py -q
```

Frontend:

```powershell
cd frontend
pnpm.cmd test
pnpm.cmd exec tsc --noEmit
pnpm.cmd lint
pnpm.cmd build
```

Docker/local configuration:

```powershell
docker --version
docker compose version
docker compose config
```

If Docker is unavailable or unsafe to start, record it as unverified. Do not fabricate success.

## Required Evidence

Create `ai-cto/RELEASE_READINESS_AUDIT.md` with:

1. Executive summary.
2. Final readiness verdict.
3. Validated system state.
4. Test and build evidence.
5. Core-flow matrix.
6. Security findings.
7. Data and migration findings.
8. Infrastructure findings.
9. UX, mobile and accessibility findings.
10. Pilot-operation findings.
11. Blockers.
12. Conditions.
13. Non-blocking improvements.
14. Recommended next tasks.
15. Exact commands and evidence.

Every finding must include:

- ID;
- title;
- severity;
- repository evidence;
- affected user;
- business impact;
- recommended resolution;
- whether it blocks a pilot;
- whether founder approval is required.

## Severity Definitions

- `CRITICAL`: unacceptable security, data-loss, destructive database, or cross-tenant risk.
- `HIGH`: core flow is broken or unsafe for a pilot.
- `MEDIUM`: important limitation with a documented workaround.
- `LOW`: polish, maintainability, accessibility, observability, or future scaling issue.

## Pilot-Readiness Decision Rules

Return `NOT_READY_FOR_PILOT` when any of these remain:

- cross-tenant access risk;
- destructive or uncontrolled production database behavior;
- broken owner login;
- broken public reservation or ordering flow;
- production files can silently disappear;
- migrations cannot initialize a clean database;
- full backend or frontend validation fails;
- production build fails;
- secrets or security settings are unsafe by default;
- critical customer data lacks validation;
- legal or operator blockers make a real pilot unsafe.

Return `READY_FOR_PILOT_WITH_CONDITIONS` only when:

- no critical blocker exists;
- core flows work;
- tests and build pass;
- remaining high-risk external dependencies are explicitly blocked or documented;
- the pilot can operate under clear limitations;
- rollback and support steps exist.

Return `READY_FOR_PILOT` only when no critical or high blocker remains.

## Allowed Small Fixes

The audit may implement fixes only when all conditions are true:

- the issue is clearly evidenced;
- severity is critical or high;
- the fix is small and isolated;
- no founder approval is needed;
- no destructive migration is involved;
- no external paid infrastructure is required;
- tests can verify the correction.

Record the finding before any fix. Large findings must become backlog tasks.

## Prohibited Unrelated Changes

- Do not merge into `main` or `ai-production-saas-upgrade`.
- Do not deploy production.
- Do not force-push.
- Do not delete approved branches.
- Do not expose or change production secrets.
- Do not change pricing, billing, domains, DNS, or legal text.
- Do not contact customers.
- Do not perform destructive database operations.
- Do not add broad E2E/browser/deployment infrastructure just to satisfy the audit.
- Do not weaken authentication, authorization, tenant isolation, validation, rate limits, CSRF protection, config blockers, tests, or production safeguards.

## Completion Evidence

Codex must provide:

- base verification evidence;
- files changed;
- audit methodology;
- exact commands and results;
- final product readiness verdict;
- blocker/condition/improvement counts;
- small fixes implemented, if any, with tests;
- validation evidence;
- implementation/audit commit hash;
- CTO review decision;
- task branch push and `autonomous-integration` integration evidence;
- confirmation that no founder-only action occurred.
