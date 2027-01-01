"""Run Hirly migrations with the same connection as the application."""
from logging.config import fileConfig

from alembic import context

from src.database.connection import get_engine
from src.database.models import Base

config = context.config
if config.config_file_name:
    fileConfig(config.config_file_name, disable_existing_loggers=False)


def run_online(connection):
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    context.configure(
        dialect_name="postgresql",
        target_metadata=Base.metadata,
        literal_binds=True,
    )
    with context.begin_transaction():
        context.run_migrations()
elif config.attributes.get("connection") is not None:
    run_online(config.attributes["connection"])
else:
    engine = get_engine()
    try:
        with engine.connect() as connection:
            run_online(connection)
    finally:
        engine.dispose()
