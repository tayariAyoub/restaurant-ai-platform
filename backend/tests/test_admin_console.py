import logging
from collections.abc import Generator
from decimal import Decimal

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api import admin
from app.core.database import Base
from app.core.security import create_access_token, hash_password, verify_password
from app.models import (
    ContactRequest,
    Conversation,
    Message,
    Order,
    Restaurant,
    Theme,
    User,
)
from app.schemas import UserCreate, UserOut
from app.services import admin_console, notifications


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
        seed_admin_console_data(session)
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db: Session) -> Generator[TestClient, None, None]:
    app = FastAPI()
    app.include_router(admin.router)

    def override_get_db() -> Generator[Session, None, None]:
        yield db

    app.dependency_overrides[admin.get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client


def seed_admin_console_data(db: Session) -> None:
    owner_one = User(
        email="owner-one@example.com",
        password_hash=hash_password("owner-password"),
        name="Owner One",
        role="RESTAURANT_OWNER",
    )
    owner_two = User(
        email="owner-two@example.com",
        password_hash=hash_password("owner-password"),
        name="Owner Two",
        role="RESTAURANT_OWNER",
    )
    super_admin = User(
        email="admin@example.com",
        password_hash=hash_password("admin-password"),
        name="Admin",
        role="SUPER_ADMIN",
    )
    db.add_all([owner_one, owner_two, super_admin])
    db.flush()

    restaurant_one = Restaurant(
        owner_id=owner_one.id,
        name="Tenant One",
        slug="tenant-one",
        city="Berlin",
        email="one@example.com",
    )
    restaurant_two = Restaurant(
        owner_id=owner_two.id,
        name="Tenant Two",
        slug="tenant-two",
        city="Berlin",
        email="two@example.com",
    )
    db.add_all([restaurant_one, restaurant_two])
    db.flush()

    db.add_all(
        [
            ContactRequest(restaurant_id=restaurant_one.id, name="Alice", email="alice@example.com"),
            ContactRequest(restaurant_id=restaurant_two.id, name="Bob", email="bob@example.com"),
            Order(
                restaurant_id=restaurant_one.id,
                public_id="order-one",
                order_type="PICKUP",
                status="NEW",
                customer_name="Alice",
                customer_phone="111",
                customer_email="alice@example.com",
                subtotal=Decimal("12.00"),
                delivery_fee=Decimal("0.00"),
                total=Decimal("12.00"),
            ),
            Order(
                restaurant_id=restaurant_two.id,
                public_id="order-two",
                order_type="PICKUP",
                status="READY",
                customer_name="Bob",
                customer_phone="222",
                customer_email="bob@example.com",
                subtotal=Decimal("14.00"),
                delivery_fee=Decimal("0.00"),
                total=Decimal("14.00"),
            ),
            Theme(
                id=20,
                key="modern",
                name="Modern",
                primary_color="#111111",
                secondary_color="#222222",
                background_color="#ffffff",
                text_color="#000000",
                font_family="Inter",
            ),
            Theme(
                id=10,
                key="classic",
                name="Classic",
                primary_color="#333333",
                secondary_color="#444444",
                background_color="#ffffff",
                text_color="#000000",
                font_family="Serif",
            ),
        ]
    )
    db.flush()

    public_conversation_one = Conversation(restaurant_id=restaurant_one.id)
    public_conversation_two = Conversation(restaurant_id=restaurant_two.id)
    test_conversation = Conversation(restaurant_id=restaurant_one.id, is_test=True)
    db.add_all([public_conversation_one, public_conversation_two, test_conversation])
    db.flush()
    db.add_all(
        [
            Message(
                conversation_id=public_conversation_one.id,
                role="assistant",
                content="I do not know.",
                is_unanswered=True,
            ),
            Message(
                conversation_id=public_conversation_two.id,
                role="assistant",
                content="I do not know.",
                is_unanswered=True,
            ),
            Message(
                conversation_id=test_conversation.id,
                role="assistant",
                content="Test conversation should be excluded.",
                is_unanswered=True,
            ),
        ]
    )
    db.commit()


def users(db: Session) -> tuple[User, User, User]:
    owner_one = db.query(User).filter_by(email="owner-one@example.com").one()
    owner_two = db.query(User).filter_by(email="owner-two@example.com").one()
    super_admin = db.query(User).filter_by(email="admin@example.com").one()
    return owner_one, owner_two, super_admin


def auth_header(email: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(email)}"}


def test_dashboard_stats_are_scoped_for_restaurant_owner(db: Session) -> None:
    owner_one, _, _ = users(db)

    stats = admin.dashboard(db=db, user=owner_one)

    assert stats.restaurants == 1
    assert stats.owners == 1
    assert stats.reservations == 1
    assert stats.conversations == 1
    assert stats.unanswered == 1
    assert stats.new_orders == 1


def test_super_admin_dashboard_counts_all_restaurants_and_owners(db: Session) -> None:
    _, _, super_admin = users(db)

    stats = admin.dashboard(db=db, user=super_admin)

    assert stats.restaurants == 2
    assert stats.owners == 2
    assert stats.reservations == 2
    assert stats.conversations == 2
    assert stats.unanswered == 2
    assert stats.new_orders == 1


def test_dashboard_reports_missing_notification_config(
    db: Session,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    owner_one, _, _ = users(db)
    monkeypatch.setattr(admin_console.settings, "smtp_host", "")
    monkeypatch.setattr(admin_console.settings, "smtp_from_email", "")
    monkeypatch.setattr(admin_console.settings, "notification_to_email", "")

    stats = admin.dashboard(db=db, user=owner_one)

    assert stats.notification_health.enabled is False
    assert stats.notification_health.status == "missing_config"
    assert stats.notification_health.missing_config == [
        "SMTP_HOST",
        "SMTP_FROM_EMAIL",
        "NOTIFICATION_TO_EMAIL",
    ]
    assert "saved in RestaurantAI" in stats.notification_health.message


def test_dashboard_reports_configured_notification_health(
    db: Session,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    owner_one, _, _ = users(db)
    monkeypatch.setattr(admin_console.settings, "smtp_host", "smtp.example.com")
    monkeypatch.setattr(admin_console.settings, "smtp_from_email", "alerts@example.com")
    monkeypatch.setattr(admin_console.settings, "notification_to_email", "owner@example.com")

    stats = admin.dashboard(db=db, user=owner_one)

    assert stats.notification_health.enabled is True
    assert stats.notification_health.status == "configured"
    assert stats.notification_health.missing_config == []
    assert "configured" in stats.notification_health.message


def test_notification_test_email_requires_authenticated_admin(client: TestClient) -> None:
    response = client.post("/admin/notifications/test-email")

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"


def test_notification_test_email_reports_missing_config_without_smtp(
    db: Session,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    owner_one, _, _ = users(db)
    monkeypatch.setattr(notifications.settings, "smtp_host", "")
    monkeypatch.setattr(notifications.settings, "smtp_from_email", "")
    monkeypatch.setattr(notifications.settings, "notification_to_email", "")

    def fail_if_called(*_: object, **__: object) -> None:
        raise AssertionError("SMTP should not be contacted when config is missing")

    monkeypatch.setattr(notifications, "send_email", fail_if_called)

    result = admin.test_notification_email(user=owner_one)

    assert result.sent is False
    assert result.status == "missing_config"
    assert result.missing_config == [
        "SMTP_HOST",
        "SMTP_FROM_EMAIL",
        "NOTIFICATION_TO_EMAIL",
    ]
    assert "not fully configured" in result.message


def test_notification_test_email_sends_when_configured(
    db: Session,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    owner_one, _, _ = users(db)
    monkeypatch.setattr(notifications.settings, "smtp_host", "smtp.example.com")
    monkeypatch.setattr(notifications.settings, "smtp_from_email", "alerts@example.com")
    monkeypatch.setattr(notifications.settings, "notification_to_email", "owner@example.com")
    monkeypatch.setattr(notifications.settings, "admin_base_url", "https://admin.example.com")
    sent_messages: list[tuple[str, str]] = []

    def fake_send_email(config: object, subject: str, body: str) -> None:
        assert getattr(config, "notification_to_email") == "owner@example.com"
        sent_messages.append((subject, body))

    monkeypatch.setattr(notifications, "send_email", fake_send_email)

    result = admin.test_notification_email(user=owner_one)

    assert result.sent is True
    assert result.status == "sent"
    assert result.missing_config == []
    assert result.message == "Test email sent to the configured notification inbox."
    assert sent_messages
    subject, body = sent_messages[0]
    assert subject == "RestaurantAI notification test"
    assert "Manual notification test" in body
    assert "Owner One <owner-one@example.com>" in body
    assert "https://admin.example.com/admin/dashboard" in body


def test_notification_test_email_returns_safe_failure_when_smtp_fails(
    db: Session,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    owner_one, _, _ = users(db)
    monkeypatch.setattr(notifications.settings, "smtp_host", "smtp.example.com")
    monkeypatch.setattr(notifications.settings, "smtp_from_email", "alerts@example.com")
    monkeypatch.setattr(notifications.settings, "notification_to_email", "owner@example.com")

    def fail_send_email(*_: object, **__: object) -> None:
        raise RuntimeError("simulated SMTP password secret leak")

    monkeypatch.setattr(notifications, "send_email", fail_send_email)

    with caplog.at_level(logging.ERROR, logger="restaurantai.notifications"):
        result = admin.test_notification_email(user=owner_one)

    assert result.sent is False
    assert result.status == "send_failed"
    assert result.missing_config == []
    assert "could not be sent" in result.message
    assert "secret" not in result.message.lower()
    assert "Failed to send notification test email" in caplog.text
    assert "secret" not in caplog.text.lower()


def test_users_list_requires_super_admin_dependency(client: TestClient) -> None:
    response = client.get("/admin/users", headers=auth_header("owner-one@example.com"))

    assert response.status_code == 403
    assert response.json()["detail"] == "Super admin required"

    response = client.get("/admin/users", headers=auth_header("admin@example.com"))

    assert response.status_code == 200
    assert {user["email"] for user in response.json()} == {
        "admin@example.com",
        "owner-one@example.com",
        "owner-two@example.com",
    }


def test_create_user_rejects_duplicate_email(db: Session) -> None:
    _, _, super_admin = users(db)

    with pytest.raises(HTTPException) as error:
        admin.create_user(
            UserCreate(
                email="owner-one@example.com",
                name="Duplicate",
                password="new-password",
                role="RESTAURANT_OWNER",
            ),
            db=db,
            _=super_admin,
        )

    assert error.value.status_code == 409
    assert error.value.detail == "Email already exists"


def test_create_user_rejects_invalid_role(db: Session) -> None:
    _, _, super_admin = users(db)

    with pytest.raises(HTTPException) as error:
        admin.create_user(
            UserCreate(
                email="new-owner@example.com",
                name="New Owner",
                password="new-password",
                role="HOST",
            ),
            db=db,
            _=super_admin,
        )

    assert error.value.status_code == 400
    assert error.value.detail == "Invalid role"


def test_create_user_hashes_password_and_preserves_response_shape(db: Session) -> None:
    _, _, super_admin = users(db)

    created = admin.create_user(
        UserCreate(
            email="new-owner@example.com",
            name="New Owner",
            password="new-password",
            role="RESTAURANT_OWNER",
        ),
        db=db,
        _=super_admin,
    )

    assert created.email == "new-owner@example.com"
    assert created.name == "New Owner"
    assert created.role == "RESTAURANT_OWNER"
    assert created.password_hash != "new-password"
    assert verify_password("new-password", created.password_hash)
    assert UserOut.model_validate(created).email == "new-owner@example.com"


def test_themes_are_listed_by_id(db: Session) -> None:
    owner_one, _, _ = users(db)

    listed_themes = admin.themes(db=db, _=owner_one)

    assert [theme.id for theme in listed_themes] == [10, 20]
