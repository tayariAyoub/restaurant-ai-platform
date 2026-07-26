# Current CTO Task

## Task ID

`RAI-018`

## Title

Perform an integrated pilot readiness re-audit after production CSP.

## State

`READY_FOR_ENGINEERING`

## Problem

RAI-017 closed the missing production frontend CSP gap. The project now needs a fresh repository-backed pilot readiness verdict that reflects the current autonomous integration state after RAI-001 through RAI-017.

The audit must be honest about what is now stronger, what remains blocked by founder/operator action, and whether any critical/high autonomous technical blocker remains before a controlled first restaurant demo or pilot.

## Repository Evidence

- `autonomous-integration` now includes approved RAI-001 through RAI-017.
- `ai-cto/RELEASE_READINESS_AUDIT.md` was last written for RAI-010 and still records pre-RAI-011 blockers such as broken lint, unverified Docker startup, missing S3 storage implementation, missing browser E2E, missing notification test email, pgvector SQLite drift noise, and missing strict CSP.
- RAI-011 through RAI-017 have since addressed several of those technical blockers.
- `ai-cto/CURRENT_STATE.md`, `ai-cto/BACKLOG.md`, `ai-cto/DECISIONS.md`, and validation evidence need to be reconciled into a new go/no-go view.
- Legal/operator pages remain placeholders and real production S3/CDN infrastructure verification still requires founder/operator inputs.

## Affected Users

- Ayoub, because he needs a clear first-demo/pilot decision rather than a stale audit.
- Future restaurant owners, because the platform should not be presented as pilot-ready if known trust, legal, or infrastructure blockers remain.
- Codex/CTO future cycles, because the next task should be selected from current evidence rather than old RAI-010 findings.

## Business Value

A current readiness audit prevents wasted engineering on lower-value features and clarifies whether Ayoub should move toward outreach, provide founder-only inputs, or authorize a specific next blocker.

## Exact Scope

Allowed:

- Inspect the current repository, CTO files, recent commits, CI/workflow configuration, frontend/backend validation commands, Docker configuration, production-readiness docs, public/customer flows, admin/owner flows, security posture, storage posture, legal/operator readiness, and deployment readiness.
- Run validation needed to support the verdict.
- Update `ai-cto/RELEASE_READINESS_AUDIT.md` with a current RAI-018 audit.
- Update CTO operating files with the audit result.
- Classify remaining blockers as autonomous technical, founder/operator required, or later/non-blocking.

Not allowed:

- Do not implement new product features.
- Do not edit frontend/backend application behavior unless the audit cannot run because of a tiny documentation/evidence typo in CTO files.
- Do not change legal content or invent final legal facts.
- Do not configure real S3/CDN credentials or paid infrastructure.
- Do not deploy.
- Do not merge into `main` or `ai-production-saas-upgrade`.
- Do not force-push.
- Do not start RAI-019 unless this audit identifies a real critical/high autonomous technical blocker.

## Acceptance Criteria

1. The audit is based on actual repository evidence and current validation, not assumptions.
2. `ai-cto/RELEASE_READINESS_AUDIT.md` is updated from stale RAI-010 findings to a current RAI-018 verdict.
3. The audit explicitly revisits at least:
   - public restaurant pages;
   - mobile/customer paths;
   - reservations/orders;
   - admin owner workflows;
   - authentication and CSRF posture;
   - tenant isolation evidence;
   - notifications;
   - storage/S3 readiness;
   - migrations/drift;
   - Docker/local demo readiness;
   - frontend lint/test/type/build/e2e gates;
   - production CSP;
   - German legal/operator readiness;
   - deployment/pilot operations.
4. Remaining blockers are ranked and labeled by who can unblock them.
5. The verdict clearly says whether RestaurantAI is ready for:
   - a founder-led local demo;
   - a controlled private pilot with one restaurant;
   - broader public production launch.
6. If no critical/high autonomous technical blocker remains, RAI-019 is not started.
7. If a critical/high autonomous technical blocker is found, the audit names exactly one next task candidate for CTO selection.
8. Validation results are recorded with exact commands and counts.

## Tests Required

Repository/CTO checks:

```powershell
git status --short --branch
git log --oneline -20
python -m json.tool ai-cto/RUN_STATE.json
git diff --check
```

Frontend:

```powershell
cd frontend
pnpm.cmd lint
pnpm.cmd test
pnpm.cmd exec tsc --noEmit
pnpm.cmd build
pnpm.cmd e2e
```

Backend:

```powershell
cd backend
python -m pytest
```

Operational:

```powershell
docker compose config
```

Do not run destructive Docker volume cleanup or production-like deployment actions.

## Risks

- A stale audit could mislead Ayoub into outreach before legal/operator or infrastructure blockers are solved.
- Overstating readiness would be worse than a conservative no-go verdict.
- Running unnecessary infrastructure actions could mutate local state or cross founder-only boundaries.

## Completion Evidence

Codex must write `ai-cto/IMPLEMENTATION_REPORT.md` with:

- files changed;
- evidence inspected;
- validation commands and results;
- readiness verdicts for local demo, controlled private pilot, and public launch;
- remaining blockers by owner;
- whether a RAI-019 autonomous task is justified;
- confirmation that no product code, legal facts, credentials, deployment, protected branch, or destructive operation changed.
