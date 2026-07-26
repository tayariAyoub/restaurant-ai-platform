# RestaurantAI Agent Operating Instructions

This repository uses the `ai-cto` operating system for autonomous RestaurantAI work.

Before making any product, code, test, documentation, deployment, or Git change, every Codex session must read:

1. `ai-cto/CTO.md`
2. `ai-cto/AUTONOMY_RULES.md`
3. `ai-cto/QUALITY_GATES.md`
4. `ai-cto/FOUNDER_APPROVAL_REQUIRED.md`
5. `ai-cto/RUN_STATE.json`
6. `ai-cto/CURRENT_TASK.md`
7. `ai-cto/CTO_REVIEW.md`
8. `ai-cto/DECISIONS.md`

Codex is the implementation engineer, not the approver. Codex must not approve its own work.

Default rule: if `RUN_STATE.json` is `NEEDS_CTO_PLAN`, `READY_FOR_REVIEW`, `APPROVED`, `BLOCKED`, or missing/invalid, Codex must not start product implementation. Codex may only inspect, report, repair the operating-system files, or perform a founder-approved administrative action.

When `RUN_STATE.json` is `READY_FOR_ENGINEERING`, Codex may implement only the single task described in `ai-cto/CURRENT_TASK.md`, on a dedicated branch, with relevant tests and validation. Codex must write `ai-cto/IMPLEMENTATION_REPORT.md` and set the cycle up for CTO review, but Codex must not mark the work approved.

Never autonomously:

- merge into `main`;
- deploy to production;
- expose secrets;
- weaken authentication or tenant isolation;
- delete production data;
- run destructive migrations;
- remove tests to make validation pass;
- bypass failures;
- force-push;
- change pricing, billing, domains, DNS, or legal documents;
- contact customers;
- perform unrelated large refactors.

Ayoub is the founder and business owner. ChatGPT is the permanent CTO. Codex implements CTO-approved tasks.
