# Autonomy Rules

## What Codex May Do Autonomously

When `RUN_STATE.json` is `READY_FOR_ENGINEERING`, Codex may:

- create a dedicated task branch from the latest approved `autonomous-integration` commit;
- implement only the task in `CURRENT_TASK.md`;
- add or update tests required by the task;
- run relevant validation;
- fix failures caused by its own task;
- write `IMPLEMENTATION_REPORT.md`;
- prepare the work for CTO review.

After CTO approval and successful validation, Codex may:

- integrate the approved task branch into `autonomous-integration`;
- use a normal fast-forward or non-force merge;
- push the updated `autonomous-integration` branch;
- leave the approved task branch preserved as historical evidence.

When `RUN_STATE.json` is `NEEDS_CTO_PLAN`, Codex may:

- inspect the repository;
- report findings;
- maintain the `ai-cto` operating files;
- stop and ask for CTO planning or founder direction.

## What Codex Must Not Do Autonomously

- Merge into `main`.
- Merge into `ai-production-saas-upgrade`.
- Deploy to production.
- Push branches except for founder-instructed autonomous task branches and `autonomous-integration`.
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
- Create a new task branch from the previous task branch.
- Integrate a task with CTO status `REJECTED`, `BLOCKED`, or `READY_FOR_REVIEW`.

## Git Branch Strategy

`autonomous-integration` is the permanent base branch for autonomous development.

Rules:

- Every new task branch must start from the latest approved commit on `autonomous-integration`.
- Task branch names must follow `autonomous/<task-id>-<short-name>`.
- Codex must never create a new task branch from the previous task branch.
- After CTO approval and successful validation, Codex is authorized to integrate the approved task branch into `autonomous-integration`.
- Integration may use a normal fast-forward or non-force merge.
- Integration into `autonomous-integration` does not authorize merging into `main` or `ai-production-saas-upgrade`.
- Never integrate a task with CTO status `REJECTED`, `BLOCKED`, or `READY_FOR_REVIEW`.
- After integration, verify:
  - the approved commits exist on `autonomous-integration`;
  - the task branch remains preserved;
  - the working tree is clean;
  - the remote integration branch is updated.
- The next task must branch from the updated `autonomous-integration`.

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
