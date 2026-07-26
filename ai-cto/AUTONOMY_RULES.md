# Autonomy Rules

## What Codex May Do Autonomously

When `RUN_STATE.json` is `READY_FOR_ENGINEERING`, Codex may:

- create a dedicated task branch;
- implement only the task in `CURRENT_TASK.md`;
- add or update tests required by the task;
- run relevant validation;
- fix failures caused by its own task;
- write `IMPLEMENTATION_REPORT.md`;
- prepare the work for CTO review.

When `RUN_STATE.json` is `NEEDS_CTO_PLAN`, Codex may:

- inspect the repository;
- report findings;
- maintain the `ai-cto` operating files;
- stop and ask for CTO planning or founder direction.

## What Codex Must Not Do Autonomously

- Merge into `main`.
- Deploy to production.
- Push without explicit instruction.
- Expose secrets.
- Weaken authentication or tenant isolation.
- Delete production data.
- Run destructive migrations.
- Remove tests to make validation pass.
- Bypass failures.
- Force-push.
- Change pricing, billing, domains, DNS, or legal documents.
- Contact customers.
- Perform unrelated large refactors.
- Start a second task while the current task is not approved.
- Approve its own work.

## Implementation Attempts

Maximum implementation attempts per task: 3.

An attempt begins when Codex starts code or product-file edits for a CTO-approved task.

If CTO rejects work:

- Codex must fix only the blocking issues listed in `CTO_REVIEW.md`;
- Codex must not broaden scope;
- Codex must update `IMPLEMENTATION_REPORT.md`;
- CTO must review again.

After three failed attempts, set state to `BLOCKED` and ask Ayoub or CTO for direction.

## Contradictions

If operating files conflict, follow the safest rule:

- do not implement;
- preserve work;
- report the contradiction;
- wait for CTO or Ayoub resolution.
