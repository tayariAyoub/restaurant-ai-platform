import mimetypes
import re
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol
from urllib.parse import quote, unquote

from fastapi import HTTPException, status

from app.core.config import settings

ALLOWED_IMAGE_TYPES = {
    "image/jpeg": {".jpg", ".jpeg"},
    "image/png": {".png"},
    "image/webp": {".webp"},
    "image/gif": {".gif"},
}
DEFAULT_IMAGE_EXTENSION = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}
ALLOWED_VIDEO_TYPES = {
    "video/mp4": {".mp4"},
}
DEFAULT_VIDEO_EXTENSION = {
    "video/mp4": ".mp4",
}
DANGEROUS_EXTENSIONS = {
    ".bat",
    ".cmd",
    ".com",
    ".dll",
    ".exe",
    ".html",
    ".js",
    ".jsp",
    ".msi",
    ".php",
    ".ps1",
    ".py",
    ".scr",
    ".sh",
    ".svg",
}
MAX_IMAGE_BYTES = 8 * 1024 * 1024
MAX_VIDEO_BYTES = 5 * 1024 * 1024
MAX_DOCUMENT_BYTES = 10 * 1024 * 1024


@dataclass(frozen=True)
class StoredFile:
    url: str
    filename: str
    path: str


class StorageProvider(Protocol):
    def save(
        self,
        restaurant_id: int,
        content: bytes,
        filename: str,
        folder: str = "",
        content_type: str | None = None,
    ) -> StoredFile:
        ...

    def delete_url(self, url: str) -> None:
        ...


class LocalStorageProvider:
    def __init__(self, root: str) -> None:
        self.root = Path(root)

    def save(
        self,
        restaurant_id: int,
        content: bytes,
        filename: str,
        folder: str = "",
        content_type: str | None = None,
    ) -> StoredFile:
        safe_name = safe_filename(filename)
        directory = self.root / str(restaurant_id)
        if folder:
            directory = directory / safe_path_segment(folder)
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / safe_name
        path.write_bytes(content)
        relative_path = "/".join(part for part in [str(restaurant_id), folder, safe_name] if part)
        return StoredFile(
            url=f"/uploads/{relative_path}",
            filename=safe_name,
            path=str(path),
        )

    def delete_url(self, url: str) -> None:
        if not url.startswith("/uploads/"):
            return
        relative = Path(url.removeprefix("/uploads/"))
        target = (self.root / relative).resolve()
        root = self.root.resolve()
        if root not in target.parents and target != root:
            return
        target.unlink(missing_ok=True)


class S3StorageProvider:
    def __init__(
        self,
        *,
        bucket: str,
        region: str,
        endpoint_url: str = "",
        public_base_url: str = "",
        key_prefix: str = "uploads",
        access_key_id: str = "",
        secret_access_key: str = "",
        client: Any | None = None,
    ) -> None:
        self.bucket = bucket.strip()
        self.region = region.strip()
        self.endpoint_url = endpoint_url.strip().rstrip("/")
        self.key_prefix = safe_s3_key_prefix(key_prefix)
        self.public_base_url = build_s3_public_base_url(
            bucket=self.bucket,
            region=self.region,
            endpoint_url=self.endpoint_url,
            public_base_url=public_base_url,
        )
        self.client = client or create_s3_client(
            region=self.region,
            endpoint_url=self.endpoint_url,
            access_key_id=access_key_id,
            secret_access_key=secret_access_key,
        )

    def save(
        self,
        restaurant_id: int,
        content: bytes,
        filename: str,
        folder: str = "",
        content_type: str | None = None,
    ) -> StoredFile:
        safe_name = safe_filename(filename)
        key = self._key_for(restaurant_id, safe_name, folder)
        self.client.put_object(
            Bucket=self.bucket,
            Key=key,
            Body=content,
            ContentType=content_type
            or mimetypes.guess_type(safe_name)[0]
            or "application/octet-stream",
        )
        return StoredFile(
            url=f"{self.public_base_url}/{quote(key, safe='/')}",
            filename=safe_name,
            path=key,
        )

    def delete_url(self, url: str) -> None:
        key = self._key_from_url(url)
        if not key:
            return
        self.client.delete_object(Bucket=self.bucket, Key=key)

    def _key_for(self, restaurant_id: int, filename: str, folder: str = "") -> str:
        parts = [self.key_prefix, str(restaurant_id)]
        if folder:
            parts.append(safe_path_segment(folder))
        parts.append(filename)
        return "/".join(part.strip("/") for part in parts if part)

    def _key_from_url(self, url: str) -> str | None:
        prefix = f"{self.public_base_url}/"
        if not url.startswith(prefix):
            return None
        key = unquote(url.removeprefix(prefix))
        if key == self.key_prefix or key.startswith(f"{self.key_prefix}/"):
            return key
        return None


class StorageService:
    def __init__(self, provider: StorageProvider) -> None:
        self.provider = provider

    def save_image(self, restaurant_id: int, content: bytes, original_filename: str | None, content_type: str | None) -> StoredFile:
        filename = validate_image_upload(content, original_filename, content_type)
        return self.provider.save(restaurant_id, content, filename, content_type=content_type)

    def save_document(self, restaurant_id: int, content: bytes, original_filename: str | None) -> StoredFile:
        filename = validate_document_upload(content, original_filename)
        return self.provider.save(restaurant_id, content, filename, folder="documents")

    def save_video(self, restaurant_id: int, content: bytes, original_filename: str | None, content_type: str | None) -> StoredFile:
        filename = validate_video_upload(content, original_filename, content_type)
        return self.provider.save(restaurant_id, content, filename, folder="videos", content_type=content_type)

    def delete_url(self, url: str) -> None:
        self.provider.delete_url(url)


def get_storage_service() -> StorageService:
    storage_provider = settings.storage_provider.strip().lower()
    if storage_provider == "local":
        return StorageService(LocalStorageProvider(settings.upload_dir))
    if storage_provider == "s3":
        return StorageService(
            S3StorageProvider(
                bucket=settings.s3_bucket,
                region=settings.s3_region,
                endpoint_url=settings.s3_endpoint_url,
                public_base_url=settings.s3_public_base_url,
                key_prefix=settings.s3_key_prefix,
                access_key_id=settings.s3_access_key_id,
                secret_access_key=settings.s3_secret_access_key,
            )
        )
    raise RuntimeError(f"Unsupported storage provider: {settings.storage_provider}")


def create_s3_client(
    *,
    region: str,
    endpoint_url: str = "",
    access_key_id: str = "",
    secret_access_key: str = "",
) -> Any:
    try:
        import boto3
        from botocore.config import Config as BotoConfig
    except ImportError as exc:
        raise RuntimeError("boto3 is required when STORAGE_PROVIDER=s3") from exc

    kwargs: dict[str, Any] = {"region_name": region}
    if endpoint_url:
        kwargs["endpoint_url"] = endpoint_url
        kwargs["config"] = BotoConfig(s3={"addressing_style": "path"})
    if access_key_id and secret_access_key:
        kwargs["aws_access_key_id"] = access_key_id
        kwargs["aws_secret_access_key"] = secret_access_key
    return boto3.client("s3", **kwargs)


def build_s3_public_base_url(
    *,
    bucket: str,
    region: str,
    endpoint_url: str = "",
    public_base_url: str = "",
) -> str:
    if public_base_url.strip():
        return public_base_url.strip().rstrip("/")
    if endpoint_url.strip():
        return f"{endpoint_url.strip().rstrip('/')}/{bucket.strip()}"
    return f"https://{bucket.strip()}.s3.{region.strip()}.amazonaws.com"


def safe_s3_key_prefix(value: str) -> str:
    parts = [safe_path_segment(part) for part in value.replace("\\", "/").split("/") if part.strip()]
    return "/".join(parts) or "uploads"


def validate_image_upload(content: bytes, original_filename: str | None, content_type: str | None) -> str:
    if content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Upload JPG, PNG, WEBP, or GIF images")
    if len(content) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="Image is larger than 8 MB")

    raw_name = Path(original_filename or "").name
    suffix = Path(raw_name).suffix.lower()
    if suffix in DANGEROUS_EXTENSIONS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File extension is not allowed")
    if suffix and suffix not in ALLOWED_IMAGE_TYPES[content_type]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Image extension does not match the uploaded file type")
    suffix = suffix or DEFAULT_IMAGE_EXTENSION[content_type]
    return f"{uuid.uuid4().hex}{suffix}"


def validate_video_upload(content: bytes, original_filename: str | None, content_type: str | None) -> str:
    if content_type not in ALLOWED_VIDEO_TYPES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Upload an MP4 loading video")
    if len(content) > MAX_VIDEO_BYTES:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="Video is larger than 5 MB")

    raw_name = Path(original_filename or "").name
    suffix = Path(raw_name).suffix.lower()
    if suffix in DANGEROUS_EXTENSIONS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File extension is not allowed")
    if suffix and suffix not in ALLOWED_VIDEO_TYPES[content_type]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Video extension does not match the uploaded file type")
    suffix = suffix or DEFAULT_VIDEO_EXTENSION[content_type]
    return f"{uuid.uuid4().hex}{suffix}"


def validate_document_upload(content: bytes, original_filename: str | None) -> str:
    if len(content) > MAX_DOCUMENT_BYTES:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="File is larger than 10 MB")
    return safe_original_filename(original_filename or "upload.txt")


def safe_original_filename(filename: str) -> str:
    name = Path(filename).name.strip() or "upload.txt"
    suffix = Path(name).suffix.lower()
    if suffix in DANGEROUS_EXTENSIONS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File extension is not allowed")
    stem = Path(name).stem or "upload"
    return f"{uuid.uuid4().hex}-{safe_path_segment(stem)}{suffix}"


def safe_filename(filename: str) -> str:
    name = Path(filename).name.strip()
    if not name:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Filename is required")
    suffix = Path(name).suffix.lower()
    if suffix in DANGEROUS_EXTENSIONS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="File extension is not allowed")
    stem = safe_path_segment(Path(name).stem)
    return f"{stem}{suffix}"


def safe_path_segment(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9._-]+", "-", value).strip(".-_")
    return cleaned[:120] or "upload"
