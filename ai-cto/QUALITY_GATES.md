# Quality Gates

Quality gates are cumulative. Use the smallest relevant validation set for documentation-only work and the full relevant validation set for product work.

## Always

- Inspect `git status` before and after work.
- Preserve unrelated local changes.
- Do not remove tests to make validation pass.
- Do not bypass failing checks.
- Do not commit secrets.
- Keep changes scoped to `CURRENT_TASK.md`.
- Run `git diff --check` before commit.

## Documentation-Only Changes

Required:

- `git diff --check`
- validate JSON files with a JSON parser when JSON changed;
- check that `RUN_STATE.json`, `CURRENT_TASK.md`, and `CTO_REVIEW.md` do not contradict each other.

## Frontend Changes

Required unless CTO explicitly narrows validation:

```powershell
cd frontend
pnpm.cmd test
pnpm.cmd build
```

Use `npm.cmd` only as a local fallback when pnpm is unavailable or blocked.

UI changes should include screenshots or a browser/runtime note for affected routes.

## Backend Changes

Required:

```powershell
cd backend
python -m pytest
```

If auth, tenant isolation, public ordering/reservations, migrations, storage, or rate limiting changed, include the relevant focused tests in the implementation report.

## Full-Stack Or Contract Changes

Required:

- backend tests;
- frontend tests;
- frontend build;
- evidence that frontend request/response assumptions match backend schemas;
- runtime smoke check when practical.

## Security And Tenant Isolation Changes

Required:

- tests proving allowed access still works;
- tests proving forbidden cross-tenant access is blocked;
- tests for unauthenticated and wrong-role access where applicable;
- no weakening of auth, token, cookie, CORS, or tenant checks without CTO and founder review.

## Migration Or Data Changes

Required:

- Alembic migration review;
- migration test where practical;
- rollback/forward notes;
- no destructive database operation without Ayoub's explicit approval.
