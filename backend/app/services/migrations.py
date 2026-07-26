from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import text

from app.core.config import settings
from app.core.database import engine


def make_alembic_config(database_url: str | None = None) -> Config:
    backend_dir = Path(__file__).resolve().parents[2]
    config = Config(str(backend_dir / "alembic.ini"))
    config.set_main_option("script_location", str(backend_dir / "alembic"))
    config.set_main_option("sqlalchemy.url", database_url or settings.database_url)
    return config


def stamp_database_head() -> None:
    command.stamp(make_alembic_config(), "head")


def upgrade_existing_database() -> None:
    """Small idempotent bridge for the original MVP database.

    A production deployment should move these statements into Alembic revisions.
    """
    statements = [
        "ALTER TABLE users ADD COLUMN IF NOT EXISTS name VARCHAR(160) NOT NULL DEFAULT ''",
        "ALTER TABLE users ADD COLUMN IF NOT EXISTS role VARCHAR(30) NOT NULL DEFAULT 'RESTAURANT_OWNER'",
        "ALTER TABLE users ADD COLUMN IF NOT EXISTS is_active BOOLEAN NOT NULL DEFAULT TRUE",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS owner_id INTEGER REFERENCES users(id) ON DELETE SET NULL",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS theme_id INTEGER REFERENCES themes(id) ON DELETE SET NULL",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS slug VARCHAR(180)",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS story TEXT NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS google_maps_url VARCHAR(1000) NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS facebook_url VARCHAR(500) NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS instagram_url VARCHAR(500) NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS tiktok_url VARCHAR(500) NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS logo_url VARCHAR(500) NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS loading_video_url VARCHAR(500) NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS loading_video_filename VARCHAR(255) NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS loading_video_size_bytes INTEGER NOT NULL DEFAULT 0",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS primary_color VARCHAR(20) NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS secondary_color VARCHAR(20) NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS background_color VARCHAR(20) NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS text_color VARCHAR(20) NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS font_family VARCHAR(120) NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS button_style VARCHAR(40) NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS homepage_style VARCHAR(40) NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS menu_style VARCHAR(40) NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS gallery_style VARCHAR(40) NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS reservations_enabled BOOLEAN NOT NULL DEFAULT TRUE",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS ordering_enabled BOOLEAN NOT NULL DEFAULT TRUE",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS delivery_enabled BOOLEAN NOT NULL DEFAULT TRUE",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS pickup_enabled BOOLEAN NOT NULL DEFAULT TRUE",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS dine_in_enabled BOOLEAN NOT NULL DEFAULT TRUE",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS chatbot_enabled BOOLEAN NOT NULL DEFAULT TRUE",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS ai_name VARCHAR(120) NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS ai_welcome_message TEXT NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS ai_tone VARCHAR(120) NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS ai_allowed_topics TEXT NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS ai_fallback_message TEXT NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS ai_escalation_message TEXT NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS ai_language VARCHAR(80) NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS ai_safety_instructions TEXT NOT NULL DEFAULT ''",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS is_published BOOLEAN NOT NULL DEFAULT TRUE",
        "ALTER TABLE restaurants ADD COLUMN IF NOT EXISTS created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()",
        "ALTER TABLE conversations ADD COLUMN IF NOT EXISTS is_test BOOLEAN NOT NULL DEFAULT FALSE",
        "ALTER TABLE messages ADD COLUMN IF NOT EXISTS is_unanswered BOOLEAN NOT NULL DEFAULT FALSE",
        "ALTER TABLE messages ADD COLUMN IF NOT EXISTS is_reviewed BOOLEAN NOT NULL DEFAULT FALSE",
        """
        CREATE TABLE IF NOT EXISTS restaurant_faqs (
            id SERIAL PRIMARY KEY,
            restaurant_id INTEGER NOT NULL REFERENCES restaurants(id) ON DELETE CASCADE,
            question VARCHAR(500) NOT NULL,
            answer TEXT NOT NULL,
            is_active BOOLEAN NOT NULL DEFAULT TRUE,
            sort_order INTEGER NOT NULL DEFAULT 0,
            source_message_id INTEGER REFERENCES messages(id) ON DELETE SET NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
        """,
        "CREATE INDEX IF NOT EXISTS ix_restaurant_faqs_restaurant_id ON restaurant_faqs(restaurant_id)",
        "UPDATE restaurants SET slug = 'restaurant-' || id WHERE slug IS NULL OR slug = ''",
        "CREATE UNIQUE INDEX IF NOT EXISTS ix_restaurants_slug ON restaurants(slug)",
        "CREATE INDEX IF NOT EXISTS ix_restaurants_owner_id ON restaurants(owner_id)",
    ]
    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))
