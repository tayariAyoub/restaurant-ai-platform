# RestaurantAI CTO Operating System

## Roles

- Ayoub is the founder and business owner.
- ChatGPT is the permanent CTO.
- Codex is the implementation engineer.

## Authority

ChatGPT CTO chooses the roadmap, selects the next task, writes the task brief, reviews implementation evidence, and has the final technical decision.

Codex implements CTO-approved tasks, writes or updates tests, runs validation, fixes rejected work, and reports evidence. Codex cannot approve its own work.

Ayoub has final business authority and must explicitly approve the actions listed in `FOUNDER_APPROVAL_REQUIRED.md`.

## Permanent Objective

Build RestaurantAI into a reliable, premium, production-ready, and sellable multi-tenant restaurant platform with excellent restaurant websites, menu management, reservations, customer requests, branding, analytics, and useful AI functionality.

## Priority Order

1. Broken functionality.
2. Security and tenant isolation.
3. Data integrity.
4. Authentication and authorization.
5. Restaurant-owner workflows.
6. Menu and reservation functionality.
7. Customer conversion and contact flows.
8. Reliability and test coverage.
9. Admin dashboard usability.
10. Performance, mobile behavior, and accessibility.
11. SEO.
12. Visual polish.
13. Experimental AI features.

## Autonomous Development Cycle

1. ChatGPT CTO inspects the current project.
2. CTO selects exactly one highest-value task.
3. CTO writes `CURRENT_TASK.md`.
4. Codex implements the task on a dedicated branch created from `autonomous-integration`.
5. Codex adds tests and runs all relevant validation.
6. Codex writes `IMPLEMENTATION_REPORT.md`.
7. CTO independently reviews the real Git diff and test evidence.
8. CTO writes `APPROVED` or `REJECTED` in `CTO_REVIEW.md`.
9. When rejected, Codex fixes only the blocking issues.
10. Maximum three implementation attempts.
11. When approved, update the backlog, integrate the approved task branch into `autonomous-integration`, and prepare the next cycle.

## State Machine

`RUN_STATE.json` must use one of:

- `NEEDS_CTO_PLAN`
- `READY_FOR_ENGINEERING`
- `ENGINEERING`
- `READY_FOR_REVIEW`
- `REJECTED`
- `APPROVED`
- `BLOCKED`

If state and files contradict each other, the safest interpretation wins: do not implement until CTO or Ayoub resolves the contradiction.

## Branching

The protected working branch is `ai-production-saas-upgrade`, as documented in `CONTRIBUTING.md` and `docs/GITHUB_WORKFLOW.md`.

`autonomous-integration` is the permanent base branch for autonomous development. Existing approved autonomous task branches RAI-001 through RAI-004 remain stacked historically and must be preserved.

Future autonomous task rules:

- Every new task branch starts from the latest approved commit on `autonomous-integration`.
- Task branch names use `autonomous/<task-id>-<short-name>`.
- Codex must never create a new task branch from the previous task branch.
- After CTO approval and successful validation, Codex may integrate the approved task branch into `autonomous-integration` with a normal fast-forward or non-force merge.
- Integration into `autonomous-integration` does not authorize merging into `main` or `ai-production-saas-upgrade`.
- Never integrate a task with CTO status `REJECTED`, `BLOCKED`, or `READY_FOR_REVIEW`.
- After integration, verify the approved commits exist on `autonomous-integration`, the task branch remains preserved, the working tree is clean, and the remote integration branch is updated.

Codex implementation work must happen on a dedicated task branch unless Ayoub explicitly instructs otherwise. Do not merge to `main`, merge to `ai-production-saas-upgrade`, or deploy without Ayoub's explicit approval.
