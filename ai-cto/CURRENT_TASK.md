# Current CTO Task

## Task ID

`RAI-011`

## Title

Restore a real frontend lint quality gate for the Next.js 16 frontend.

## State

`READY_FOR_ENGINEERING`

## Problem

RAI-010 found that RestaurantAI is `NOT_READY_FOR_PILOT` partly because the configured frontend lint quality gate fails before checking application source. `frontend/package.json` uses `"lint": "next lint"`, but the installed framework is Next.js 16.2.9, where the old Next-integrated lint command is no longer the valid lint path. ESLint is not installed in the frontend package and no ESLint configuration file exists.

This is a release blocker because the team cannot honestly claim full frontend validation is green while the configured lint command fails.

## Repository Evidence

- `frontend/package.json`:
  - `next`: `16.2.9`
  - `react`: `19.2.7`
  - no `eslint` dependency;
  - no `eslint-config-next` dependency;
  - script: `"lint": "next lint"`.
- `pnpm.cmd exec next --version` reports `Next.js v16.2.9`.
- `pnpm.cmd exec eslint --version` fails because `eslint` is not installed.
- Repository file search found no `.eslintrc`, `eslint.config.*`, or `.eslintignore`.
- `.github/workflows/ci.yml` runs frontend tests and build but does not run lint.
- `ai-cto/RELEASE_READINESS_AUDIT.md` records `pnpm.cmd lint` failing with `Invalid project directory provided, no such directory: ...\frontend\lint`.
- Current Next.js guidance for Next 16 is to run ESLint directly rather than `next lint`, with flat ESLint config support.

## Affected Users

- Ayoub as founder/operator because release confidence is overstated when lint is broken.
- Future engineers because CI does not enforce the same frontend code-quality gate locally.
- Restaurant owners indirectly because lint can catch React, accessibility, and correctness mistakes before demos.

## Business Value

Restoring a real lint gate removes the highest safe RAI-010 blocker and improves release discipline before first restaurant outreach.

## Exact Scope

Allowed:

- Add the minimal ESLint packages needed for a Next.js 16 + TypeScript frontend.
- Add a maintainable ESLint flat config for the existing `frontend` source layout.
- Change `frontend/package.json` so `pnpm lint` runs ESLint directly.
- Update `frontend/pnpm-lock.yaml` as required by dependency changes.
- Add a frontend CI lint step that runs the repaired lint command.
- Fix genuine lint violations when changes are small, low-risk, and clearly within the lint task.
- Update CTO operating files and implementation evidence.

Not allowed:

- Remove linting or replace it with a command that always succeeds.
- Add blanket ignores for application source.
- Disable large classes of rules without repository evidence.
- Insert mass `eslint-disable` comments.
- Remove source files from lint coverage.
- Downgrade dependencies to restore obsolete `next lint`.
- Broadly reformat or refactor frontend code.
- Change backend code, schemas, API contracts, auth, tenant isolation, pricing, legal content, domains, deployment, or production secrets.

## Acceptance Criteria

1. `pnpm.cmd lint` runs successfully in `frontend`.
2. The lint command uses real ESLint execution, not `next lint` and not a no-op.
3. Application source remains meaningfully covered, including `app`, `components`, and `lib`.
4. Ignore coverage is limited to generated/build/cache/dependency artifacts.
5. No blanket source-code suppression or broad rule disable is introduced.
6. CI runs the repaired frontend lint command before or alongside frontend tests/build.
7. Frontend tests pass.
8. TypeScript check passes.
9. Frontend production build passes.
10. `git diff --check` passes.
11. `ai-cto/RUN_STATE.json` parses as JSON.

## Tests And Validation Required

Run from `frontend`:

```powershell
pnpm.cmd lint
pnpm.cmd test
pnpm.cmd exec tsc --noEmit
pnpm.cmd build
```

Run from repository root:

```powershell
git diff --check
python -m json.tool ai-cto/RUN_STATE.json
```

Backend tests are only required if backend or shared operational files change. CI workflow changes do not require backend tests unless they alter backend execution.

## Violation Handling

When real lint findings appear:

- classify findings by correctness, React Hooks, accessibility, unsafe code, maintainability, or style;
- fix correctness, React Hooks, accessibility, and unsafe-code issues;
- fix small maintainability/style findings when low-risk;
- defer only non-blocking warnings when they require broad refactors, and document them in `IMPLEMENTATION_REPORT.md`.

## Risks

- Adding ESLint can surface many legacy style findings. Keep fixes narrow and avoid broad formatting churn.
- A too-narrow ignore/configuration could hide application files. CTO review must inspect config and coverage.
- A too-strict config could create noisy pilot-blocking work unrelated to real product safety. Prefer the framework-recommended baseline and minimal targeted adjustments.

## Completion Evidence

Codex must write `ai-cto/IMPLEMENTATION_REPORT.md` with:

- root cause summary;
- package/config/script/CI changes;
- installed lint package versions;
- exact lint coverage and ignore rationale;
- lint findings and fixes;
- validation commands and results;
- files changed;
- commit hash;
- confirmation that no founder-only action occurred.
