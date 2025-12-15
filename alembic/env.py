import os
import sys
from alembic import context
from sqlalchemy import create_engine

# Alembic Config object
config = context.config

# ⛔ DO NOT use fileConfig (breaks in Docker)
# from logging.config import fileConfig
# fileConfig(config.config_file_name)

# Make app importable
sys.path.append(os.path.abspath(os.path.join(__file__, "..", "..")))

# Import metadata
from app.db.base import Base

target_metadata = Base.metadata

# ✅ IMPORTANT: Alembic must use SYNC driver

DATABASE_URL = os.getenv(
    "ALEMBIC_DATABASE_URL",
    "postgresql://postgres:postgres@db:5432/authdb"
)


config.set_main_option("sqlalchemy.url", DATABASE_URL)


def run_migrations_offline():
    context.configure(
        url=DATABASE_URL,
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    engine = create_engine(DATABASE_URL)

    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
