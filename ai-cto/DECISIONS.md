# Architecture And Product Decisions

## 2026-07-26 - Establish Autonomous CTO System

Decision: Create an `ai-cto` operating system and `AGENTS.md` so future Codex sessions follow the CTO/Codex/founder workflow.

Reasoning:

- RestaurantAI now has enough frontend, backend, admin, public-site, and production-hardening surface area that autonomous work needs strict scope control.
- Codex must not approve its own implementation.
- Founder approval boundaries must be explicit for merge, deployment, billing, legal, customer communication, destructive data operations, and business-model changes.

Consequences:

- Initial run state is `NEEDS_CTO_PLAN`.
- No first product task is implemented in this setup commit.
- Future engineering must start from `CURRENT_TASK.md` and end with `IMPLEMENTATION_REPORT.md` plus independent CTO review.
