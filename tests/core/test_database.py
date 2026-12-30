from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager

import pytest
import pytest_asyncio
from alembic.config import Config as AlembicConfig
from sqlalchemy import String, func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from databases.sqlite_database import SqliteDatabase
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path
    from collections.abc import AsyncIterator

# makes the file independent of the asyncio_mode setting
pytestmark = pytest.mark.asyncio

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

CREATE_TABLES_REVISION = (
    REVISION_HEADER
    + """
def upgrade() -> None:
    op.create_table(
        "widgets",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("name", sa.String, nullable=False),
    )
    op.create_table(
        "parts",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("widget_id", sa.Integer, sa.ForeignKey("widgets.id"), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("parts")
    op.drop_table("widgets")
"""
)

BROKEN_REVISION = (
    REVISION_HEADER
    + """
def upgrade() -> None:
    raise RuntimeError("migration exploded")


def downgrade() -> None:
    pass
"""
)

SCHEMA_TABLES = {"widgets", "parts", "alembic_version"}


def make_alembic_config(root: Path, revision_source: str) -> AlembicConfig:
    migrations = root / "migrations"
    versions = migrations / "versions"
    versions.mkdir(parents=True)

    (migrations / "env.py").write_text(ENV_PY, encoding="utf-8")
    (versions / "0001_init.py").write_text(revision_source, encoding="utf-8")

    config = AlembicConfig()
    config.set_main_option("script_location", str(migrations))

    return config


class Base(DeclarativeBase):
    pass


class Widget(Base):
    __tablename__ = "widgets"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String)


# --- fixtures and helpers


@asynccontextmanager
async def open_database(
    path: Path,
    config: AlembicConfig,
) -> AsyncIterator[SqliteDatabase]:
    db = SqliteDatabase(path=path, alembic_config=config)

    try:
        yield db
    finally:
        await db.close()


@pytest.fixture
def alembic_config(tmp_path: Path) -> AlembicConfig:
    return make_alembic_config(tmp_path / "alembic", CREATE_TABLES_REVISION)


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "app.db"


@pytest_asyncio.fixture
async def database(
    db_path: Path,
    alembic_config: AlembicConfig,
) -> AsyncIterator[SqliteDatabase]:
    async with open_database(db_path, alembic_config) as db:
        yield db


@pytest_asyncio.fixture
async def migrated_database(database: SqliteDatabase) -> SqliteDatabase:
    # main.py runs the migrations in a worker thread, so the tests do the same
    await asyncio.to_thread(database.run_migrations)

    return database


async def table_names(db: SqliteDatabase) -> set[str]:
    async with db.session() as session:
        rows = (
            await session.execute(
                text("select name from sqlite_master where type = 'table'"),
            )
        ).scalars()

        return set(rows)


async def widget_names(db: SqliteDatabase) -> list[str]:
    async with db.session() as session:
        return list((await session.execute(select(Widget.name))).scalars())


async def count_widgets(db: SqliteDatabase) -> int:
    async with db.session() as session:
        return (
            await session.execute(select(func.count()).select_from(Widget))
        ).scalar_one()


# --- engine and connection setup


async def test_database_file_is_created_lazily(
    database: SqliteDatabase,
    db_path: Path,
) -> None:
    assert not db_path.exists()  # create_engine() does not connect

    await table_names(database)

    assert db_path.exists()


async def test_pragmas_are_applied_to_every_new_connection(
    database: SqliteDatabase,
) -> None:
    # two sessions open at once force two separate connections
    async with database.session() as first, database.session() as second:
        for session in (first, second):
            foreign_keys = (
                await session.execute(text("PRAGMA foreign_keys"))
            ).scalar_one()
            busy_timeout = (
                await session.execute(text("PRAGMA busy_timeout"))
            ).scalar_one()

            assert foreign_keys == 1
            assert busy_timeout == 5000


async def test_foreign_keys_are_enforced(
    migrated_database: SqliteDatabase,
) -> None:
    with pytest.raises(IntegrityError):
        async with migrated_database.session() as session:
            await session.execute(
                text("insert into parts (widget_id) values (999)"),
            )


# --- sessions


async def test_session_commits_on_success(
    migrated_database: SqliteDatabase,
) -> None:
    async with migrated_database.session() as session:
        session.add(Widget(name="kept"))

    assert await widget_names(migrated_database) == ["kept"]


async def test_session_rolls_back_on_error(
    migrated_database: SqliteDatabase,
) -> None:
    with pytest.raises(RuntimeError, match="boom"):
        async with migrated_database.session() as session:
            session.add(Widget(name="discarded"))
            await session.flush()  # the row really reaches the database first

            msg = "boom"
            raise RuntimeError(msg)

    assert await count_widgets(migrated_database) == 0


async def test_objects_stay_readable_after_the_session_closes(
    migrated_database: SqliteDatabase,
) -> None:
    async with migrated_database.session() as session:
        widget = Widget(name="sprocket")
        session.add(widget)

    # expire_on_commit=False: no DetachedInstanceError on attribute access
    assert widget.name == "sprocket"
    assert widget.id is not None


# --- migrations


async def test_run_migrations_creates_the_schema(
    migrated_database: SqliteDatabase,
) -> None:
    assert await table_names(migrated_database) >= SCHEMA_TABLES


async def test_schema_and_data_are_persisted_in_the_file(
    migrated_database: SqliteDatabase,
    db_path: Path,
    alembic_config: AlembicConfig,
) -> None:
    """A fresh instance on the same file must see the schema and the data.

    An in-memory database, or a migration URL pointing somewhere else, would
    pass every other test in this file.
    """
    async with migrated_database.session() as session:
        session.add(Widget(name="gear"))

    async with open_database(db_path, alembic_config) as other:
        assert await table_names(other) >= SCHEMA_TABLES
        assert await widget_names(other) == ["gear"]


async def test_run_migrations_is_idempotent(
    migrated_database: SqliteDatabase,
) -> None:
    await asyncio.to_thread(migrated_database.run_migrations)

    async with migrated_database.session() as session:
        versions = (
            (
                await session.execute(
                    text("select version_num from alembic_version"),
                )
            )
            .scalars()
            .all()
        )

    assert versions == ["0001"]


async def test_failed_migration_propagates(
    tmp_path: Path,
    db_path: Path,
) -> None:
    broken = make_alembic_config(tmp_path / "broken", BROKEN_REVISION)

    async with open_database(db_path, broken) as db:
        with pytest.raises(RuntimeError, match="migration exploded"):
            await asyncio.to_thread(db.run_migrations)

        # the database is still usable after a failed migration
        assert "widgets" not in await table_names(db)


# --- concurrency


async def test_concurrent_writers_do_not_hit_database_is_locked(
    migrated_database: SqliteDatabase,
) -> None:
    async def write_many(writer: int) -> None:
        for i in range(25):
            async with migrated_database.session() as session:
                session.add(Widget(name=f"{writer}-{i}"))

    # each writer checks out its own connection, so the writes really overlap
    results = await asyncio.gather(
        *(write_many(writer) for writer in range(4)),
        return_exceptions=True,
    )

    assert results == [None] * 4
    assert await count_widgets(migrated_database) == 100
