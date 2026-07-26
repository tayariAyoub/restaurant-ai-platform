# RestaurantAI Backlog

Backlog priority follows `CTO.md`: broken functionality, security, tenant isolation, data integrity, auth, owner workflows, menu/reservation functionality, customer conversion, reliability, admin usability, performance/mobile/accessibility, SEO, visual polish, then experimental AI.

## Top Ten

1. Harden frontend admin authentication around HttpOnly cookie support.
   - Evidence: backend supports optional `AUTH_COOKIE_ENABLED`; frontend login and admin shell still store/read `restaurant_ai_token` from `localStorage`.
   - Value: reduces token exposure risk before real pilots.

2. Make the Wise & Ayo premium reservation/contact form submit through the real public reservation API or clearly gate it as static demo-only.
   - Evidence: `WiseAyoTheme.tsx` handles reservation submission locally; backend public reservation API exists.
   - Value: fixes a visible broken customer conversion flow.

3. Audit and close tenant-isolation gaps across every admin mutation endpoint.
   - Evidence: many admin endpoints exist for restaurants, categories, menu items, images, loading videos, documents, FAQs, reservations, orders, drivers, and delivery; tenant access is service-level and already tested in parts.
   - Value: protects multi-tenant data and owner trust.

4. Convert production database startup to explicit Alembic-only operation.
   - Evidence: Alembic migrations exist; non-production still has startup schema mutation compatibility; docs say production must run Alembic explicitly.
   - Value: protects production data integrity.

5. Add a production-suitable upload storage path or hard production blocker for local-only uploads.
   - Evidence: `STORAGE_PROVIDER` currently supports only `local`; images, documents, and videos are product features.
   - Value: prevents data loss in hosted deployments.

6. Add owner-visible notification status and fallback guidance for orders and reservations.
   - Evidence: email notification service logs missing SMTP or send failure but admin UI does not surface notification health.
   - Value: reduces missed order/reservation risk.

7. Strengthen reservation/contact data model and validation.
   - Evidence: `ContactRequest.requested_at` is a string; public reservation payload stores date/time in a loose field.
   - Value: improves data integrity and owner workflow reliability.

8. Add end-to-end smoke coverage for public order, reservation, login, and owner dashboard happy paths.
   - Evidence: backend and frontend unit/component tests exist; no browser E2E suite is present in package scripts.
   - Value: catches integration failures before demos.

9. Improve admin dashboard actionability for first restaurant pilots.
   - Evidence: admin pages and analytics overview exist; README demo flow depends on owner workflow confidence.
   - Value: helps owners understand what to do next.

10. Define production legal/operator content handoff and configuration boundaries.
    - Evidence: German Impressum/Datenschutz placeholder pages exist and docs warn legal content must be adapted.
    - Value: avoids presenting placeholder legal content as launch-ready.

## Later

- Add stronger Content Security Policy once API docs and frontend asset needs are understood.
- Improve mobile accessibility checks for public routes and admin workflows.
- Add backup/restore documentation and automated restore verification.
- Expand AI setup quality scoring and unanswered-question workflows.
- Improve SEO for multiple restaurant slugs and theme variants.
- Review whether legacy routes such as `/restaurant`, `/contact`, and `/chat` should remain public long term.
- Decide whether the committed `restaurant-ai-platform-last-work.zip` should remain in the repository.
