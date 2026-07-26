# Current CTO Task

## Task ID

`RAI-016`

## Title

Add dialect-aware Alembic drift verification for pgvector.

## State

`READY_FOR_ENGINEERING`

## Problem

RAI-010 found that a temporary SQLite `alembic check` reported a type mismatch for `knowledge_chunks.embedding`: the SQLite migration intentionally creates JSON, while the SQLAlchemy model declares `Vector(1536)` for PostgreSQL pgvector retrieval. This makes migration drift checks noisy and harder to trust.

The product should keep Alembic type comparison meaningful without treating the known non-PostgreSQL pgvector representation as real drift.

## Repository Evidence

- `backend/alembic/env.py` configures Alembic with `compare_type=True`.
- `backend/alembic/versions/20260627_0001_initial_schema.py` creates `knowledge_chunks.embedding` as `Vector(1536)` only on PostgreSQL and `sa.JSON()` otherwise.
- `backend/app/models.py` declares `KnowledgeChunk.embedding` as `Vector(1536)`.
- `backend/tests/test_alembic_migrations.py` currently checks single head and SQLite upgrade, but does not run `alembic check`.
- `ai-cto/RELEASE_READINESS_AUDIT.md` records the false-positive SQLite drift report for `knowledge_chunks.embedding`.
- `ai-cto/BACKLOG.md` lists PostgreSQL-aware migration drift verification as the highest safe blocker after founder-only legal/S3 work.

## Affected Users

- Engineers and operators validating migrations before a demo or pilot.
- Ayoub when judging whether the project has real production-readiness gates.
- Future restaurant owners indirectly, because trustworthy migrations reduce data-loss and deployment risk.

## Business Value

A reliable drift check prevents accidental schema/model divergence while avoiding false alarms from the intentional SQLite fallback for pgvector. This improves data integrity confidence without requiring paid infrastructure.

## Exact Scope

Allowed:

- Add a narrow Alembic type-comparison callable in `backend/alembic/env.py`.
- Suppress only the intentional non-PostgreSQL `knowledge_chunks.embedding` `Vector(1536)` comparison noise.
- Keep Alembic type comparison enabled for all other columns and dialects.
- Add or update backend migration tests so SQLite upgrade followed by Alembic drift check passes.
- Update migration documentation only if needed to explain the local drift-check behavior.

Not allowed:

- Do not disable `compare_type` globally.
- Do not suppress all pgvector checks.
- Do not suppress all SQLite type checks.
- Do not edit models to match SQLite.
- Do not create an Alembic revision unless actual schema drift is discovered and proven.
- Do not run destructive database operations.
- Do not require paid PostgreSQL infrastructure.
- Do not touch frontend code.
- Do not change auth, tenant isolation, public APIs, pricing, legal text, deployment, production secrets, or protected branches.
- Do not merge into `main` or `ai-production-saas-upgrade`.
- Do not deploy.

## Acceptance Criteria

1. Alembic type comparison remains enabled.
2. The custom comparator returns normal/default behavior for PostgreSQL and for all non-embedding columns.
3. The custom comparator suppresses only the known non-PostgreSQL `knowledge_chunks.embedding` pgvector fallback mismatch.
4. `tests/test_alembic_migrations.py` includes a drift-check test that runs `command.check` after upgrading a temporary SQLite database to head.
5. The migration drift test passes without generating a new migration.
6. No model, migration revision, or database schema behavior changes.
7. Documentation states how local SQLite drift checks handle the pgvector fallback.
8. Full backend validation passes.

## Tests Required

Backend:

```powershell
cd backend
python -m pytest tests/test_alembic_migrations.py
python -m pytest
```

Final checks:

```powershell
git diff --check
python -m json.tool ai-cto/RUN_STATE.json
```

Frontend validation is not required unless frontend files change.

## Risks

- Over-suppressing type comparison would hide real migration drift.
- The comparator must be narrow enough that PostgreSQL pgvector drift remains visible in real PostgreSQL environments.
- SQLite can still differ from PostgreSQL in other ways; this task only addresses the known pgvector false positive.

## Completion Evidence

Codex must write `ai-cto/IMPLEMENTATION_REPORT.md` with:

- files changed;
- exact comparator behavior;
- migration test added or updated;
- validation commands and results;
- confirmation that no schema, model, migration revision, destructive database operation, frontend code, protected branch merge, or deployment occurred.
