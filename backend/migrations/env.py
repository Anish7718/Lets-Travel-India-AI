from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine
from sqlalchemy import pool

from backend.app.core.config import settings
from backend.app.db.session import Base

# Import models so SQLAlchemy registers their metadata
from backend.app import models


# Alembic Config
config = context.config

# Logging Configuration
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Database Metadata
target_metadata = Base.metadata

# Database URL from .env
DATABASE_URL = settings.DATABASE_URL


def run_migrations_offline() -> None:
    """Run migrations without creating an Engine."""

    context.configure(
        url=DATABASE_URL,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations using a live database connection."""

    connectable = create_engine(
        DATABASE_URL,
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()

    connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()