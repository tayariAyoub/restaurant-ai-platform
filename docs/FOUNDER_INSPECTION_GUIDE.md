# RestaurantAI Founder Inspection Guide

Use this guide to inspect the current RestaurantAI product locally from three perspectives:

- restaurant customer;
- restaurant owner;
- RestaurantAI platform administrator.

This is a local founder-inspection demo, not a production deployment. The demo uses local Docker containers, local demo credentials, local demo seed data, placeholder legal pages, local upload storage, and no real SMTP/S3/OpenAI secrets unless you configure them yourself.

## Quick Start

Open PowerShell or Command Prompt:

```powershell
cd C:\Users\tayar\Desktop\restaurant-ai-platform
docker compose --env-file .env.example up --build -d
```

Wait until the backend is ready:

```powershell
docker compose --env-file .env.example ps
```

Then open:

- Customer website: http://localhost:3000/restaurants/bella-napoli
- Admin login: http://localhost:3000/admin/login
- Backend health: http://localhost:8000/health
- Backend readiness: http://localhost:8000/health/ready
- API docs: http://localhost:8000/docs

## Local Demo Credentials

These credentials are for local/private demo use only. Do not use them for production.

| Persona | Email | Password |
| --- | --- | --- |
| Restaurant owner | `owner@restaurantai.com` | `owner12345` |
| Platform super-admin | `admin@restaurantai.com` | `admin12345` |

The login page shows local demo helper buttons only when the frontend was built with `NEXT_PUBLIC_SHOW_DEMO_CREDENTIALS=true`, which `.env.example` enables for local inspection.

## Customer URLs

Use Bella Napoli as the main inspection restaurant.

| Area | URL |
| --- | --- |
| Homepage | http://localhost:3000/restaurants/bella-napoli |
| Menu and pickup order flow | http://localhost:3000/restaurants/bella-napoli/menu |
| Reservations | http://localhost:3000/restaurants/bella-napoli/reservations |
| Restaurant contact details | http://localhost:3000/restaurants/bella-napoli/contact |
| Customer request form | http://localhost:3000/contact |
| Gallery | http://localhost:3000/restaurants/bella-napoli/gallery |
| Events/private dining | http://localhost:3000/restaurants/bella-napoli/events |
| Order tracking pattern | `http://localhost:3000/restaurants/bella-napoli/orders/<public-order-id>` |
| Premium Wise & Ayo theme | http://localhost:3000/restaurants/wise-and-ayo |

The exact order tracking URL is created after a customer order is submitted. The order confirmation includes the public order ID.

## Owner URLs

Sign in at http://localhost:3000/admin/login with:

- `owner@restaurantai.com`
- `owner12345`

Then inspect:

| Area | URL |
| --- | --- |
| Owner dashboard | http://localhost:3000/admin/dashboard |
| Restaurant list visible to owner | http://localhost:3000/admin/restaurants |
| Bella Napoli public site shortcut | http://localhost:3000/restaurants/bella-napoli |

In a clean local seeded demo, Bella Napoli has restaurant ID `1`, so these direct URLs should work:

| Area | URL |
| --- | --- |
| Restaurant information | http://localhost:3000/admin/restaurants/1/edit |
| Menu management | http://localhost:3000/admin/restaurants/1/menu |
| Images/media | http://localhost:3000/admin/restaurants/1/images |
| Website design | http://localhost:3000/admin/restaurants/1/design |
| AI knowledge/chatbot | http://localhost:3000/admin/restaurants/1/chatbot |
| Orders | http://localhost:3000/admin/restaurants/1/orders |
| Reservations | http://localhost:3000/admin/restaurants/1/reservations |
| Customers/activity | http://localhost:3000/admin/restaurants/1/customers |

If you have reused local Docker volumes from earlier work, the restaurant ID may be different. In that case, use http://localhost:3000/admin/restaurants and open Bella Napoli from the card links.

## Platform Admin URLs

Sign in at http://localhost:3000/admin/login with:

- `admin@restaurantai.com`
- `admin12345`

Then inspect:

| Area | URL |
| --- | --- |
| Platform dashboard | http://localhost:3000/admin/dashboard |
| All restaurants | http://localhost:3000/admin/restaurants |
| Create restaurant | http://localhost:3000/admin/restaurants/new |
| Users and owners | http://localhost:3000/admin/users |
| Visual builder | http://localhost:3000/admin/builder |

Platform admin can see all restaurants and users. Restaurant owner accounts see only restaurants assigned to them.

## Customer Inspection Checklist

1. Open http://localhost:3000/restaurants/bella-napoli.
2. Check the first impression: hero, restaurant name, images, opening/contact details, and premium mobile layout.
3. On a phone-sized viewport, confirm the mobile quick-action bar appears for menu, reservation/contact, phone, and location/contact.
4. Open http://localhost:3000/restaurants/bella-napoli/menu.
5. Add one or more menu items to the cart.
6. Create a pickup order with demo customer details.
7. Copy or open the public order tracking link from the confirmation.
8. Open http://localhost:3000/restaurants/bella-napoli/reservations.
9. Submit a reservation request with a future date/time.
10. Open http://localhost:3000/restaurants/bella-napoli/contact to inspect restaurant address, phone, email, and opening hours.
11. Open http://localhost:3000/contact to submit a simple customer request/reservation-style message.
12. Open gallery and events pages to inspect the supporting conversion paths.
13. Try the AI chat only as an optional demo. Without `OPENAI_API_KEY`, it should fail gracefully or explain that AI is unavailable.

## Owner Inspection Checklist

1. Log in as `owner@restaurantai.com`.
2. Open the dashboard and confirm the role label is `RESTAURANT_OWNER`.
3. Confirm only Bella Napoli is visible in the restaurant list.
4. Confirm the reservation and order created during customer inspection appear in dashboard counts and the restaurant operations pages.
5. Open orders and inspect the new pickup order.
6. Open reservations and inspect the new reservation/contact request.
7. Open menu management and confirm seeded menu categories and items are editable.
8. Open images/media and confirm local demo upload controls are present.
9. Open AI knowledge/chatbot and inspect FAQs/knowledge controls.
10. Inspect notification health on the dashboard. With `.env.example`, SMTP is intentionally missing, so the test-email action should show a safe missing-config result instead of exposing secrets.
11. Use the sign-out button before switching personas.

## Platform Admin Inspection Checklist

1. Log in as `admin@restaurantai.com`.
2. Confirm the role label is `SUPER_ADMIN`.
3. Open the platform dashboard and compare it with the owner dashboard.
4. Open restaurants and confirm platform-wide restaurant visibility.
5. Open users and confirm owner/user management is visible only to the super-admin.
6. Open create restaurant to inspect the setup flow, but do not create throwaway records unless you intentionally want local demo data changes.
7. Open visual builder to inspect theme/site creation tools.
8. Confirm the platform admin can navigate to restaurant management pages that an owner can access only for assigned restaurants.
9. Sign out when done.

## Implemented, Partial, And Missing

Implemented for local inspection:

- public restaurant website;
- menu browsing;
- pickup and dine-in ordering UI, with backend order creation;
- order confirmation and public tracking;
- reservation/contact request creation;
- owner dashboard and operations visibility;
- platform admin restaurants/users views;
- local notification-health and test-email status;
- local image/document uploads using Docker volume storage;
- premium Wise & Ayo public theme route.

Partial or local-demo only:

- delivery UI is intentionally hidden on the public menu until fees/settings are production-ready;
- the restaurant-specific contact page is contact details only; the working customer request form is currently the global `/contact` route backed by `/api/contact`;
- AI chat requires `OPENAI_API_KEY` for real answers;
- email notifications require real SMTP settings;
- uploaded media is local Docker volume storage unless S3 is configured;
- analytics are dashboard-level operational metrics, not a full reporting suite;
- legal pages are placeholder content and must be adapted by the operator before public launch.

## Verified Clean-Seed Values

In the isolated RAI-019 Docker verification, a clean `.env.example` seed produced:

| Value | Result |
| --- | --- |
| Bella Napoli restaurant ID | `1` |
| Bella Napoli slug | `bella-napoli` |
| Owner email | `owner@restaurantai.com` |
| Owner role | `RESTAURANT_OWNER` |
| Platform admin email | `admin@restaurantai.com` |
| Platform admin role | `SUPER_ADMIN` |
| SMTP test-email status with `.env.example` | `missing_config` |

If the normal local demo already has existing volumes, these IDs can differ. Use the restaurant cards in http://localhost:3000/admin/restaurants when in doubt.

Missing for hosted pilot/production:

- final German Impressum/Datenschutz content from the real operator;
- real production S3/CDN bucket verification;
- real SMTP sender-domain and inbox deliverability verification;
- production secrets, HTTPS domain, monitoring, backups, and support runbook;
- production deployment approval.

## Backend And API URLs

| Area | URL |
| --- | --- |
| Health | http://localhost:8000/health |
| Readiness | http://localhost:8000/health/ready |
| API docs | http://localhost:8000/docs |
| Public Bella Napoli API | http://localhost:8000/api/restaurants/bella-napoli |

## Stop, Restart, And Reset

Stop containers without deleting local demo data:

```powershell
cd C:\Users\tayar\Desktop\restaurant-ai-platform
docker compose --env-file .env.example stop
```

Restart after stopping:

```powershell
cd C:\Users\tayar\Desktop\restaurant-ai-platform
docker compose --env-file .env.example up --build -d
```

Stop and remove containers without deleting named volumes:

```powershell
cd C:\Users\tayar\Desktop\restaurant-ai-platform
docker compose --env-file .env.example down
```

Warning: the next command removes the local demo database and uploaded local demo files for this Compose project. Use it only when you intentionally want a clean local seed.

```powershell
cd C:\Users\tayar\Desktop\restaurant-ai-platform
docker compose --env-file .env.example down --volumes --remove-orphans
docker compose --env-file .env.example up --build -d
```

## Pre-Demo Sanity Check

Before showing RestaurantAI to anyone, run:

```powershell
cd C:\Users\tayar\Desktop\restaurant-ai-platform
docker compose --env-file .env.example ps
```

Then open:

- http://localhost:3000/restaurants/bella-napoli
- http://localhost:3000/admin/login
- http://localhost:8000/health/ready

If the backend readiness page is not `ok`, wait another minute and refresh. If it still fails, inspect logs:

```powershell
docker compose --env-file .env.example logs backend
```
