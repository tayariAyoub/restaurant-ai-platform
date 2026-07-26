# RestaurantAI Backlog

Backlog priority follows `CTO.md`: broken functionality, security, tenant isolation, data integrity, auth, owner workflows, menu/reservation functionality, customer conversion, reliability, admin usability, performance/mobile/accessibility, SEO, visual polish, then experimental AI.

## Top Ten Active

1. Improve admin dashboard actionability for first restaurant pilots.
   - Evidence: admin pages and analytics overview exist; README demo flow depends on owner workflow confidence.
   - Value: helps owners understand what to do next.

2. Define production legal/operator content handoff and configuration boundaries.
   - Evidence: German Impressum/Datenschutz placeholder pages exist and docs warn legal content must be adapted.
   - Value: avoids presenting placeholder legal content as launch-ready.

3. Add a stricter production Content Security Policy.
   - Evidence: `docs/PRODUCTION_READINESS.md` says strict Content Security Policy is not implemented yet.
   - Value: improves browser-side production security before public pilots.

4. Add backup/restore documentation and automated restore verification.
    - Evidence: production readiness docs mention deployment gaps, but backup/restore drills are not implemented or tested.
    - Value: improves recoverability for real operators.

5. Improve mobile accessibility checks for public routes and admin workflows.
    - Evidence: responsive/component tests exist, but no dedicated accessibility workflow is documented in package scripts.
    - Value: reduces customer conversion and owner-dashboard usability risk on phones.

6. Implement durable S3-compatible upload storage.
    - Evidence: RAI-005 blocks production with `STORAGE_PROVIDER=local`; no durable upload provider exists yet.
    - Value: enables safe production use of images, videos, and AI knowledge documents.

7. Add notification delivery audit trail or test-email action.
    - Evidence: RAI-006 shows notification config health, but there is no owner-visible delivery history or test-send action.
    - Value: helps operators verify alerts before opening to real customers.

8. Review legacy public routes and demo fallback exposure.
    - Evidence: legacy public routes such as `/contact`, `/menu`, `/restaurant`, and `/chat` are still referenced in the repository alongside slug-based restaurant routes.
    - Value: reduces confusing demo surface area before real restaurant outreach.

9. Add browser E2E smoke coverage for critical public and admin UI paths.
    - Evidence: RAI-009 adds backend route-level smoke coverage, but no Playwright/Cypress/browser E2E suite is present in package scripts.
    - Value: catches UI integration failures that backend route tests cannot see.

10. Improve SEO for multiple restaurant slugs and theme variants.
    - Evidence: slug-based public routes and sitemap generation exist, but SEO maturity beyond current route metadata remains a later backlog item.
    - Value: improves restaurant discoverability after core production hardening.

## Completed

- RAI-001: Make the Wise & Ayo premium reservation form submit through the real public reservation API.
  - Completed on branch `autonomous/rai-001-wise-ayo-reservations`.
  - Evidence: `WiseAyoTheme.tsx` now submits to `/restaurants/${restaurant.slug}/reservations`; `WiseAyoTheme.test.tsx` covers success, API failure, and disabled reservations.
- RAI-002: Support HttpOnly cookie admin sessions in the frontend.
  - Completed on branch `autonomous/rai-002-cookie-admin-sessions`.
  - Evidence: `NEXT_PUBLIC_AUTH_COOKIE_ENABLED` controls frontend cookie-session behavior; tests cover login storage, admin shell gating, logout, and `adminRequest` credentials/header behavior.
- RAI-003: Close admin tenant-isolation coverage gaps for media and document mutations.
  - Completed on branch `autonomous/rai-003-tenant-media-isolation`.
  - Evidence: `test_tenant_safety.py` now covers image upload, nested image delete, loading-video upload/delete, and document upload/listing tenant boundaries.
- RAI-004: Make startup database mutation explicitly local-only and directly tested.
  - Completed on branch `autonomous/rai-004-alembic-startup-safety`.
  - Evidence: `AUTO_MIGRATE_ON_STARTUP` now defaults to disabled when unset; backend tests prove production and disabled startup paths do not call schema creation or the legacy bridge.
- RAI-005: Block production startup when upload storage is local-only.
  - Completed on branch `autonomous/rai-005-production-storage-blocker`.
  - Evidence: production config now rejects `STORAGE_PROVIDER=local`; local/demo storage remains allowed outside production and storage tests still pass.
- RAI-006: Show owner-visible email notification health on the admin dashboard.
  - Completed on branch `autonomous/rai-006-notification-health-dashboard`.
  - Evidence: `/admin/dashboard` now includes non-secret notification health; owner and super-admin dashboards show configured/missing email alert state with tests.
- RAI-007: Strengthen reservation/contact validation and reservation status integrity.
  - Completed on branch `autonomous/rai-007-reservation-contact-validation`.
  - Evidence: `ContactCreate` now trims/bounds public reservation/contact payloads, rejects clearly past machine-readable requested times, preserves natural-language requested times, and reservation statuses are limited to the owner UI's supported values with tests.
- RAI-008: Add CSRF origin protection for cookie-auth admin mutations.
  - Completed on branch `autonomous/rai-008-cookie-admin-csrf`.
  - Evidence: unsafe cookie-auth admin mutations now require a trusted frontend `Origin` or fallback `Referer`, while safe methods, bearer calls, and public routes remain unblocked with tests.
- RAI-009: Add critical backend smoke coverage for first-demo customer and owner flows.
  - Completed on branch `autonomous/rai-009-demo-smoke-coverage`.
  - Evidence: `test_demo_smoke.py` now walks owner login, `/auth/me`, public restaurant details, public reservation creation, public pickup order creation, public order tracking, and owner dashboard/orders/reservations visibility through mounted API routers.

## Later

- Expand AI setup quality scoring and unanswered-question workflows.
