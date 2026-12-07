from logging.config import fileConfig
import os
os.environ['LAUNCHLOOP_MIGRATIONS'] = '1'
from alembic import context
from sqlalchemy import create_engine, pool
from app import Base

config = context.config
if config.config_file_name: fileConfig(config.config_file_name)
target_metadata = Base.metadata

def _database_url():
    url = os.getenv('DATABASE_URL', config.get_main_option('sqlalchemy.url'))
    if url.startswith('postgres://'):
        return 'postgresql+psycopg://' + url[len('postgres://'):]
    if url.startswith('postgresql://'):
        return 'postgresql+psycopg://' + url[len('postgresql://'):]
    return url

def run_migrations_offline():
    context.configure(url=_database_url(), target_metadata=target_metadata, literal_binds=True, dialect_opts={'paramstyle':'named'})
    with context.begin_transaction(): context.run_migrations()

def run_migrations_online():
    connectable = create_engine(_database_url(), poolclass=pool.NullPool)
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction(): context.run_migrations()

if context.is_offline_mode(): run_migrations_offline()
else: run_migrations_online()
