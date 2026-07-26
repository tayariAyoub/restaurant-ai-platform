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

## 2026-07-26 - Connect Premium Demo Reservations To Real API

Decision: Approve RAI-001 on `autonomous/rai-001-wise-ayo-reservations`.

Reasoning:

- Wise & Ayo is the current premium demo theme and its reservation form previously produced a local fake success state.
- The backend already has a public reservation API, admin reservation records, service-setting enforcement, and email notification hooks.
- Connecting the themed form to the existing API improves first-demo trust and restaurant-owner value without changing backend contracts.

Consequences:

- Wise & Ayo reservations now submit to `/restaurants/${restaurant.slug}/reservations`.
- The form collects email and optional phone because the backend reservation schema requires email and operators need contact details.
- Seating preference and special requests are preserved in the existing `message` field.
- Broader reservation modeling, availability, and guest confirmation remain future backlog items.
