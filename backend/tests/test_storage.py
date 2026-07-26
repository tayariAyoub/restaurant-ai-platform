from pathlib import Path

import pytest
from fastapi import HTTPException

from app.core.config import settings
from app.services import storage as storage_module
from app.services.storage import (
    S3StorageProvider,
    StorageService,
    build_s3_public_base_url,
    get_storage_service,
)


class FakeS3Client:
    def __init__(self) -> None:
        self.put_calls: list[dict] = []
        self.delete_calls: list[dict] = []

    def put_object(self, **kwargs) -> None:
        self.put_calls.append(kwargs)

    def delete_object(self, **kwargs) -> None:
        self.delete_calls.append(kwargs)


@pytest.fixture()
def local_storage(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(settings, "storage_provider", "local")
    monkeypatch.setattr(settings, "upload_dir", str(tmp_path))
    return get_storage_service()


def test_local_image_upload_stores_safe_url_and_file(local_storage) -> None:
    stored = local_storage.save_image(
        restaurant_id=7,
        content=b"fake-png",
        original_filename="hero image.png",
        content_type="image/png",
    )

    assert stored.url.startswith("/uploads/7/")
    assert stored.url.endswith(".png")
    assert Path(stored.path).exists()
    assert Path(stored.path).read_bytes() == b"fake-png"


def test_image_upload_rejects_invalid_content_type(local_storage) -> None:
    with pytest.raises(HTTPException) as error:
        local_storage.save_image(
            restaurant_id=7,
            content=b"<script>",
            original_filename="logo.png",
            content_type="text/html",
        )

    assert error.value.status_code == 400


def test_image_upload_rejects_dangerous_extension(local_storage) -> None:
    with pytest.raises(HTTPException) as error:
        local_storage.save_image(
            restaurant_id=7,
            content=b"not-safe",
            original_filename="logo.php",
            content_type="image/png",
        )

    assert error.value.status_code == 400


def test_image_upload_rejects_extension_content_type_mismatch(local_storage) -> None:
    with pytest.raises(HTTPException) as error:
        local_storage.save_image(
            restaurant_id=7,
            content=b"not-a-jpeg",
            original_filename="hero.jpg",
            content_type="image/png",
        )

    assert error.value.status_code == 400


def test_image_upload_rejects_oversized_file(local_storage) -> None:
    with pytest.raises(HTTPException) as error:
        local_storage.save_image(
            restaurant_id=7,
            content=b"x" * (8 * 1024 * 1024 + 1),
            original_filename="hero.png",
            content_type="image/png",
        )

    assert error.value.status_code == 413


def test_video_upload_stores_safe_url_and_file(local_storage) -> None:
    stored = local_storage.save_video(
        restaurant_id=7,
        content=b"fake-mp4",
        original_filename="loading screen.mp4",
        content_type="video/mp4",
    )

    assert stored.url.startswith("/uploads/7/videos/")
    assert stored.url.endswith(".mp4")
    assert Path(stored.path).exists()
    assert Path(stored.path).read_bytes() == b"fake-mp4"


def test_video_upload_rejects_invalid_content_type(local_storage) -> None:
    with pytest.raises(HTTPException) as error:
        local_storage.save_video(
            restaurant_id=7,
            content=b"not-video",
            original_filename="loading.mp4",
            content_type="video/quicktime",
        )

    assert error.value.status_code == 400


def test_video_upload_rejects_dangerous_extension(local_storage) -> None:
    with pytest.raises(HTTPException) as error:
        local_storage.save_video(
            restaurant_id=7,
            content=b"not-safe",
            original_filename="loading.php",
            content_type="video/mp4",
        )

    assert error.value.status_code == 400


def test_video_upload_rejects_oversized_file(local_storage) -> None:
    with pytest.raises(HTTPException) as error:
        local_storage.save_video(
            restaurant_id=7,
            content=b"x" * (5 * 1024 * 1024 + 1),
            original_filename="loading.mp4",
            content_type="video/mp4",
        )

    assert error.value.status_code == 413


def test_document_upload_uses_safe_unique_filename(local_storage) -> None:
    stored = local_storage.save_document(
        restaurant_id=7,
        content=b"restaurant policy",
        original_filename="../reservation policy.txt",
    )

    assert stored.url.startswith("/uploads/7/documents/")
    assert stored.filename.endswith("-reservation-policy.txt")
    assert ".." not in stored.filename
    assert Path(stored.path).exists()


def test_document_upload_rejects_dangerous_extension(local_storage) -> None:
    with pytest.raises(HTTPException) as error:
        local_storage.save_document(
            restaurant_id=7,
            content=b"dangerous",
            original_filename="policy.php",
        )

    assert error.value.status_code == 400


def test_document_upload_rejects_oversized_file(local_storage) -> None:
    with pytest.raises(HTTPException) as error:
        local_storage.save_document(
            restaurant_id=7,
            content=b"x" * (10 * 1024 * 1024 + 1),
            original_filename="policy.txt",
        )

    assert error.value.status_code == 413


def test_s3_image_upload_stores_safe_key_and_public_url() -> None:
    client = FakeS3Client()
    storage = StorageService(
        S3StorageProvider(
            bucket="restaurant-assets",
            region="eu-central-1",
            public_base_url="https://cdn.example.com/assets",
            key_prefix="uploads",
            client=client,
        )
    )

    stored = storage.save_image(
        restaurant_id=7,
        content=b"fake-png",
        original_filename="../hero image.png",
        content_type="image/png",
    )

    assert len(client.put_calls) == 1
    put_call = client.put_calls[0]
    assert put_call["Bucket"] == "restaurant-assets"
    assert put_call["Key"].startswith("uploads/7/")
    assert put_call["Key"].endswith(".png")
    assert put_call["Body"] == b"fake-png"
    assert put_call["ContentType"] == "image/png"
    assert stored.path == put_call["Key"]
    assert stored.url == f"https://cdn.example.com/assets/{put_call['Key']}"


def test_s3_document_upload_uses_documents_folder_and_guessed_content_type() -> None:
    client = FakeS3Client()
    storage = StorageService(
        S3StorageProvider(
            bucket="restaurant-assets",
            region="eu-central-1",
            public_base_url="https://cdn.example.com/assets",
            key_prefix="restaurant-ai/uploads",
            client=client,
        )
    )

    stored = storage.save_document(
        restaurant_id=7,
        content=b"allergy policy",
        original_filename="allergy policy.txt",
    )

    assert len(client.put_calls) == 1
    put_call = client.put_calls[0]
    assert put_call["Key"].startswith("restaurant-ai/uploads/7/documents/")
    assert put_call["Key"].endswith("-allergy-policy.txt")
    assert put_call["ContentType"] == "text/plain"
    assert stored.url == f"https://cdn.example.com/assets/{put_call['Key']}"


def test_s3_delete_only_deletes_urls_from_configured_public_base() -> None:
    client = FakeS3Client()
    provider = S3StorageProvider(
        bucket="restaurant-assets",
        region="eu-central-1",
        public_base_url="https://cdn.example.com/assets",
        key_prefix="uploads",
        client=client,
    )

    stored = provider.save(
        restaurant_id=7,
        content=b"fake-png",
        filename="hero.png",
        content_type="image/png",
    )

    provider.delete_url("https://evil.example.com/assets/uploads/7/hero.png")
    provider.delete_url("https://cdn.example.com/assets/private/7/hero.png")
    provider.delete_url(stored.url)

    assert client.delete_calls == [
        {"Bucket": "restaurant-assets", "Key": stored.path},
    ]


def test_s3_public_base_url_defaults_to_endpoint_bucket_url() -> None:
    assert (
        build_s3_public_base_url(
            bucket="restaurant-assets",
            region="eu-central-1",
            endpoint_url="https://objects.example.com",
        )
        == "https://objects.example.com/restaurant-assets"
    )


def test_get_storage_service_can_build_s3_provider(monkeypatch: pytest.MonkeyPatch) -> None:
    client = FakeS3Client()
    monkeypatch.setattr(settings, "storage_provider", "s3")
    monkeypatch.setattr(settings, "s3_bucket", "restaurant-assets")
    monkeypatch.setattr(settings, "s3_region", "eu-central-1")
    monkeypatch.setattr(settings, "s3_endpoint_url", "")
    monkeypatch.setattr(settings, "s3_public_base_url", "https://cdn.example.com/assets")
    monkeypatch.setattr(settings, "s3_key_prefix", "uploads")
    monkeypatch.setattr(settings, "s3_access_key_id", "")
    monkeypatch.setattr(settings, "s3_secret_access_key", "")
    monkeypatch.setattr(storage_module, "create_s3_client", lambda **_: client)

    service = get_storage_service()
    stored = service.save_video(
        restaurant_id=7,
        content=b"fake-mp4",
        original_filename="loading.mp4",
        content_type="video/mp4",
    )

    assert client.put_calls[0]["Key"].startswith("uploads/7/videos/")
    assert client.put_calls[0]["ContentType"] == "video/mp4"
    assert stored.url.startswith("https://cdn.example.com/assets/uploads/7/videos/")
