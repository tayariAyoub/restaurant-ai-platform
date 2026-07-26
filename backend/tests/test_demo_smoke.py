from collections.abc import Generator
from datetime import datetime, timedelta
from decimal import Decimal

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api import admin, auth, public
from app.core.config import settings
from app.core.database import Base
from app.core.security import hash_password
from app.models import MenuCategory, MenuItem, Restaurant, Theme, User


@pytest.fixture()
def db() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    session = TestingSessionLocal()
    try:
        seed_demo_smoke_data(session)
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db: Session, monkeypatch: pytest.MonkeyPatch) -> Generator[TestClient, None, None]:
    monkeypatch.setattr(settings, "api_prefix", "/api")
    monkeypatch.setattr(settings, "auth_cookie_enabled", False)
    monkeypatch.setattr(public, "notify_new_contact_request", lambda *_: True)
    monkeypatch.setattr(public, "notify_new_order", lambda *_: True)

    app = FastAPI()
    app.include_router(auth.router, prefix=settings.api_prefix)
    app.include_router(public.router, prefix=settings.api_prefix)
    app.include_router(admin.router, prefix=settings.api_prefix)

    def override_get_db() -> Generator[Session, None, None]:
        yield db

    app.dependency_overrides[auth.get_db] = override_get_db
    app.dependency_overrides[public.get_db] = override_get_db
    app.dependency_overrides[admin.get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client


def seed_demo_smoke_data(db: Session) -> None:
    owner = User(
        email="owner@example.com",
        password_hash=hash_password("owner-password"),
        name="Owner",
        role="RESTAURANT_OWNER",
        is_active=True,
    )
    theme = Theme(
        key="premium-smoke",
        name="Premium Smoke",
        description="Smoke-test theme",
        primary_color="#111111",
        secondary_color="#f97316",
        background_color="#ffffff",
        text_color="#111111",
        font_family="Inter",
    )
    db.add_all([owner, theme])
    db.flush()

    restaurant = Restaurant(
        owner_id=owner.id,
        theme_id=theme.id,
        name="Smoke Bistro",
        slug="smoke-bistro",
        tagline="A reliable demo restaurant",
        description="A focused smoke-test restaurant for RestaurantAI demos.",
        address="Demo Street 1",
        city="Berlin",
        postal_code="10115",
        phone="+49 30 123456",
        email="hello@smoke-bistro.example",
        opening_hours='{"friday":"12:00-22:00"}',
        reservations_enabled=True,
        ordering_enabled=True,
        delivery_enabled=True,
        pickup_enabled=True,
        dine_in_enabled=True,
        is_published=True,
    )
    db.add(restaurant)
    db.flush()

    category = MenuCategory(
        restaurant_id=restaurant.id,
        name="Mains",
        description="Signature dishes",
        sort_order=1,
    )
    db.add(category)
    db.flush()

    db.add(
        MenuItem(
            category_id=category.id,
            name="Demo Pasta",
            description="Fresh pasta for the smoke flow",
            price=Decimal("12.50"),
            is_available=True,
        )
    )
    db.commit()


def bearer_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def future_requested_at() -> str:
    return (datetime.now() + timedelta(days=7)).replace(microsecond=0).isoformat(
        timespec="minutes"
    )


def test_first_demo_customer_to_owner_flow_smoke(client: TestClient) -> None:
    login_response = client.post(
        "/api/auth/login",
        json={"email": "owner@example.com", "password": "owner-password"},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    headers = bearer_headers(token)

    me_response = client.get("/api/auth/me", headers=headers)
    assert me_response.status_code == 200
    assert me_response.json()["email"] == "owner@example.com"

    restaurant_response = client.get("/api/restaurants/smoke-bistro")
    assert restaurant_response.status_code == 200
    restaurant = restaurant_response.json()
    assert restaurant["name"] == "Smoke Bistro"
    assert restaurant["categories"][0]["name"] == "Mains"
    menu_item_id = restaurant["categories"][0]["items"][0]["id"]

    reservation_response = client.post(
        "/api/restaurants/smoke-bistro/reservations",
        json={
            "name": "Demo Guest",
            "email": "guest@example.com",
            "phone": "+49 30 987654",
            "party_size": 2,
            "requested_at": future_requested_at(),
            "message": "Window table if possible",
        },
    )
    assert reservation_response.status_code == 201
    reservation = reservation_response.json()
    assert reservation["email"] == "guest@example.com"
    assert reservation["status"] == "new"

    order_response = client.post(
        "/api/restaurants/smoke-bistro/orders",
        json={
            "order_type": "PICKUP",
            "customer_name": "Order Guest",
            "customer_phone": "+49 30 111222",
            "customer_email": "order@example.com",
            "notes": "Ready as soon as possible",
            "items": [{"menu_item_id": menu_item_id, "quantity": 2}],
        },
    )
    assert order_response.status_code == 201
    order = order_response.json()
    assert order["order_type"] == "PICKUP"
    assert order["status"] == "NEW"
    assert order["public_id"]
    assert order["items"][0]["item_name"] == "Demo Pasta"
    assert Decimal(order["total"]) == Decimal("25.00")

    tracking_response = client.get(
        f"/api/restaurants/smoke-bistro/orders/{order['public_id']}"
    )
    assert tracking_response.status_code == 200
    assert tracking_response.json()["public_id"] == order["public_id"]

    dashboard_response = client.get("/api/admin/dashboard", headers=headers)
    assert dashboard_response.status_code == 200
    dashboard = dashboard_response.json()
    assert dashboard["restaurants"] == 1
    assert dashboard["reservations"] == 1
    assert dashboard["new_orders"] == 1

    overview_response = client.get("/api/admin/restaurants-overview", headers=headers)
    assert overview_response.status_code == 200
    overview = overview_response.json()
    assert len(overview) == 1
    restaurant_id = overview[0]["id"]
    assert overview[0]["slug"] == "smoke-bistro"
    assert overview[0]["new_reservations"] == 1
    assert overview[0]["new_orders"] == 1

    admin_orders_response = client.get(
        f"/api/admin/restaurants/{restaurant_id}/orders", headers=headers
    )
    assert admin_orders_response.status_code == 200
    assert [admin_order["public_id"] for admin_order in admin_orders_response.json()] == [
        order["public_id"]
    ]

    admin_reservations_response = client.get(
        f"/api/admin/restaurants/{restaurant_id}/reservations", headers=headers
    )
    assert admin_reservations_response.status_code == 200
    assert [
        admin_reservation["email"]
        for admin_reservation in admin_reservations_response.json()
    ] == ["guest@example.com"]
