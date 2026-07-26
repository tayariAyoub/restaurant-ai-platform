# RestaurantAI Roadmap

This roadmap is based only on repository evidence available on 2026-07-26.

## Phase 0 - Autonomous Operating System

Status: in progress.

Goal: establish the CTO/Codex execution protocol, quality gates, approval rules, state machine, and backlog.

Exit criteria:

- `ai-cto` files exist.
- `RUN_STATE.json` is valid and starts at `NEEDS_CTO_PLAN`.
- Future Codex sessions are instructed through `AGENTS.md`.

## Phase 1 - Safety And Broken Flow Hardening

Goal: remove first-sale blockers in existing functionality before adding product scope.

Focus:

- admin auth/session hardening;
- tenant isolation regression review across all admin endpoints;
- real reservation/customer-request behavior in public premium themes;
- migration discipline and production startup safety;
- notification reliability and owner visibility;
- upload handling safety and durability plan.

## Phase 2 - Owner Workflow Readiness

Goal: make the admin dashboard practical for a restaurant owner during a pilot.

Focus:

- setup checklist accuracy;
- menu editing confidence;
- order and reservation triage ergonomics;
- image/document management clarity;
- dashboard actions that answer "what should I do next?"

## Phase 3 - Public Conversion Readiness

Goal: make public restaurant websites convert visitors into calls, reservations, orders, and trust.

Focus:

- mobile-first route checks;
- public contact/reservation/order success states;
- accessibility basics;
- SEO metadata and structured data;
- theme consistency without breaking existing architecture.

## Phase 4 - Production Deployment Readiness

Goal: prepare for real hosted pilots.

Focus:

- durable storage provider beyond local filesystem;
- explicit Alembic migration workflow;
- backups and restore drills;
- monitoring and structured logs;
- secure cookie sessions by default;
- environment validation for production.

## Phase 5 - Useful AI Expansion

Goal: expand AI only after the operational platform is reliable.

Focus:

- grounded restaurant-specific answers;
- unanswered-question owner workflow;
- safe knowledge ingestion;
- AI setup quality scoring;
- no hallucinated prices, availability, allergens, or policy claims.
