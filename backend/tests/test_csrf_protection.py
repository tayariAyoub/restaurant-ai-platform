import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.csrf import ADMIN_CSRF_REJECTION_DETAIL, csrf_origin_middleware


@pytest.fixture(autouse=True)
def csrf_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "auth_cookie_enabled", True)
    monkeypatch.setattr(settings, "auth_cookie_name", "restaurant_ai_access_token")
    monkeypatch.setattr(settings, "api_prefix", "/api")
    monkeypatch.setattr(settings, "frontend_origin", "https://owner.restaurantai.example")
    monkeypatch.setattr(settings, "frontend_url", "https://owner.restaurantai.example")


@pytest.fixture()
def client() -> TestClient:
    app = FastAPI()
    app.middleware("http")(csrf_origin_middleware)

    @app.post("/api/admin/restaurants/1")
    def mutate_admin() -> dict[str, bool]:
        return {"ok": True}

    @app.patch("/api/admin/restaurants/1")
    def patch_admin() -> dict[str, bool]:
        return {"ok": True}

    @app.get("/api/admin/restaurants/1")
    def read_admin() -> dict[str, bool]:
        return {"ok": True}

    @app.post("/api/restaurants/bella-napoli/reservations")
    def public_reservation() -> dict[str, bool]:
        return {"ok": True}

    return TestClient(app)


def add_auth_cookie(client: TestClient) -> None:
    client.cookies.set(settings.auth_cookie_name, "cookie-token")


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"Origin": "null"},
        {"Origin": "https://evil.example"},
        {"Referer": "https://evil.example/form"},
        {"Origin": "not-a-valid-origin"},
    ],
)
def test_cookie_admin_mutations_reject_missing_or_untrusted_origin(
    client: TestClient,
    headers: dict[str, str],
) -> None:
    add_auth_cookie(client)

    response = client.post("/api/admin/restaurants/1", headers=headers)

    assert response.status_code == 403
    assert response.json()["detail"] == ADMIN_CSRF_REJECTION_DETAIL


def test_cookie_admin_mutation_allows_trusted_origin(client: TestClient) -> None:
    add_auth_cookie(client)

    response = client.post(
        "/api/admin/restaurants/1",
        headers={"Origin": "https://owner.restaurantai.example"},
    )

    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_cookie_admin_mutation_allows_trusted_referer_when_origin_is_absent(
    client: TestClient,
) -> None:
    add_auth_cookie(client)

    response = client.patch(
        "/api/admin/restaurants/1",
        headers={"Referer": "https://owner.restaurantai.example/admin/restaurants/1"},
    )

    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_cookie_admin_safe_methods_do_not_require_origin(client: TestClient) -> None:
    add_auth_cookie(client)

    response = client.get("/api/admin/restaurants/1")

    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_cookie_public_mutations_are_not_checked_by_admin_csrf_middleware(
    client: TestClient,
) -> None:
    add_auth_cookie(client)

    response = client.post("/api/restaurants/bella-napoli/reservations")

    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_bearer_admin_mutations_without_cookie_are_not_checked(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/admin/restaurants/1",
        headers={"Authorization": "Bearer token"},
    )

    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_bearer_admin_mutations_with_cookie_are_not_checked(
    client: TestClient,
) -> None:
    add_auth_cookie(client)

    response = client.post(
        "/api/admin/restaurants/1",
        headers={"Authorization": "Bearer token"},
    )

    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_csrf_middleware_is_disabled_when_cookie_auth_is_disabled(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(settings, "auth_cookie_enabled", False)
    add_auth_cookie(client)

    response = client.post("/api/admin/restaurants/1")

    assert response.status_code == 200
    assert response.json() == {"ok": True}
