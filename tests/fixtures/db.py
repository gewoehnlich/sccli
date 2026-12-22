from collections.abc import AsyncIterator
from pathlib import Path

import pytest

from core.database import AlembicConfig
from core.di_container import DiContainer
from databases.sqlite_database import SqliteDatabase

ENV_PY = """
from alembic import context
from sqlalchemy import create_engine, pool

config = context.config
url = config.get_main_option("sqlalchemy.url")
assert url is not None

engine = create_engine(url, poolclass=pool.NullPool)
with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=None)
    with context.begin_transaction():
        context.run_migrations()
"""


REVISION_HEADER = """
revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

import sqlalchemy as sa
from alembic import op
"""

CREATE_WIDGETS_REVISION = (
    REVISION_HEADER
    + """
def upgrade() -> None:
    op.create_table(
        "widgets",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("name", sa.String, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("widgets")
"""
)


def make_alembic_config(root: Path, revision_source: str) -> AlembicConfig:
    migrations = root / "migrations"
    versions = migrations / "versions"
    versions.mkdir(parents=True)

    (migrations / "env.py").write_text(ENV_PY, encoding="utf-8")
    (versions / "0001_init.py").write_text(revision_source, encoding="utf-8")

    config = AlembicConfig()
    config.set_main_option("script_location", str(migrations))

    return config


@pytest.fixture
def alembic_config(tmp_path: Path) -> AlembicConfig:
    return make_alembic_config(tmp_path / "alembic", CREATE_WIDGETS_REVISION)


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    di_container: DiContainer = DiContainer()
    tests_database_name: str = (
        di_container.config.provided.tests.database.name or "tests.db"
    )
    return tmp_path / tests_database_name


@pytest.fixture
async def database(
    db_path: Path,
    alembic_config: AlembicConfig,
) -> AsyncIterator[SqliteDatabase]:
    db = SqliteDatabase(path=db_path, alembic_config=alembic_config)
    yield db
    await db.close()
