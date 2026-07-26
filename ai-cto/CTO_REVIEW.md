# CTO Review

Review status: `PENDING`

No implementation is ready for CTO review.

When a task reaches `READY_FOR_REVIEW`, ChatGPT CTO must independently inspect:

- real Git diff;
- implementation report;
- test changes;
- validation command output;
- affected product behavior;
- security, tenant isolation, data integrity, and regression risk.

The CTO decision must be exactly one of:

- `APPROVED`
- `REJECTED`

If rejected, CTO must list only blocking issues Codex should fix. Codex may attempt fixes up to three implementation attempts total.
