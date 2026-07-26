# Implementation Report

Task: `RAI-016` - Add dialect-aware Alembic drift verification for pgvector.

Branch: `autonomous/rai-016-pgvector-migration-drift`.

Implementation status: `APPROVED`.

## Summary

Added a narrow Alembic type-comparison callback so local non-PostgreSQL drift checks do not report the known `knowledge_chunks.embedding` false positive. Alembic type comparison remains enabled for all other columns and normal PostgreSQL environments.

Implementation commit reviewed: `3973f55`.

The regression test now upgrades a temporary SQLite database to Alembic head and runs `command.check(config)` so migration drift verification is exercised by pytest.

## Files Changed

- `backend/alembic/env.py`
- `backend/tests/test_alembic_migrations.py`
- `docs/DATABASE_MIGRATIONS.md`
- `ai-cto/IMPLEMENTATION_REPORT.md`
- `ai-cto/RUN_STATE.json`

## Comparator Behavior

`backend/alembic/env.py` now passes `compare_column_types` to Alembic `context.configure`.

The comparator returns `False` only when all of these are true:

- the active migration dialect is not PostgreSQL;
- the metadata table is `knowledge_chunks`;
- the metadata column is `embedding`;
- the metadata type is `pgvector.sqlalchemy.Vector`.

For PostgreSQL and all other columns, it returns `None`, which lets Alembic use normal/default type comparison behavior.

## Tests Added

`backend/tests/test_alembic_migrations.py` adds:

```python
def test_alembic_check_has_no_sqlite_pgvector_false_positive(tmp_path):
    database_url = f"sqlite:///{tmp_path / 'migration-drift.db'}"
    config = make_alembic_config(database_url)

    command.upgrade(config, "head")

    command.check(config)
```

This proves a freshly upgraded SQLite migration database no longer reports the intentional pgvector/JSON fallback mismatch as drift.

## Documentation

`docs/DATABASE_MIGRATIONS.md` now documents `alembic check` and explains the single local-dialect exception for `knowledge_chunks.embedding`.

## Validation Results

Focused migration tests:

```powershell
cd backend
python -m pytest tests/test_alembic_migrations.py
```

Result: passed, `3 passed`.

Focused migration tests after callback signature cleanup:

```powershell
cd backend
python -m pytest tests/test_alembic_migrations.py
```

Result: passed, `3 passed`.

Full backend:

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

- No model change was made.
- No Alembic revision was created.
- No database schema behavior changed.
- No destructive database operation was run.
- No frontend code changed.
- No dependency was added.
- No protected branch merge, production deployment, legal text, pricing, or secret change occurred.
- This does not replace a future PostgreSQL-backed drift check in a real pilot environment; it makes the existing local drift gate trustworthy for the known pgvector fallback.
