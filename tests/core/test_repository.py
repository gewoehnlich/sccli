from __future__ import annotations

from typing import Any, TYPE_CHECKING

import pytest
from alembic.config import Config as AlembicConfig
from dependency_injector import providers
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError, InvalidRequestError
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from core.di import Di
from core.repository import Repository
from databases.sqlite_database import SqliteDatabase
from models.account import Account
from models.track import Track
from models.user import User

if TYPE_CHECKING:
    from pathlib import Path
    from collections.abc import AsyncGenerator, Sequence

# --- test-only tables and repositories


class Base(DeclarativeBase):
    """Separate base, so test tables never end up in the real Model.metadata."""


class Widget(Base):
    __tablename__ = "widgets"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    color: Mapped[str | None]


class Gadget(Base):
    __tablename__ = "gadgets"

    code: Mapped[str] = mapped_column(primary_key=True)
    label: Mapped[str]


# Widget and Gadget are not subclasses of the project's Model, hence the ignores.
# Use the exact rule name your basedpyright reports for a bound violation.
class WidgetRepository(Repository[Widget]):  # pyright: ignore[reportInvalidTypeArguments]
    model = Widget


class GadgetRepository(Repository[Gadget]):  # pyright: ignore[reportInvalidTypeArguments]
    model = Gadget


# --- fixtures and helpers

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
        sa.Column("color", sa.String, nullable=True),
    )
    op.create_table(
        "gadgets",
        sa.Column("code", sa.String, primary_key=True),
        sa.Column("label", sa.String, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("widgets")
    op.drop_table("gadgets")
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
    return tmp_path / "app.db"


@pytest.fixture
async def database(
    db_path: Path,
    alembic_config: AlembicConfig,
) -> AsyncGenerator[SqliteDatabase]:
    db = SqliteDatabase(path=db_path, alembic_config=alembic_config)
    db.run_migrations()

    try:
        yield db
    finally:
        await db.close()


@pytest.fixture
def widgets(database: SqliteDatabase) -> WidgetRepository:
    return WidgetRepository(database=database)


@pytest.fixture
def gadgets(database: SqliteDatabase) -> GadgetRepository:
    return GadgetRepository(database=database)


async def count_rows(database: SqliteDatabase, model: type[Base]) -> int:
    async with database.session() as session:
        return (
            await session.scalar(select(func.count()).select_from(model)) or 0
        )


async def find(
    repository: WidgetRepository,
    **filters: Any,
) -> Sequence[Widget]:
    # `get` is annotated `**kwargs: dict[str, Any]`, which type checkers read as
    # "every value is a dict". This helper keeps that out of the tests.
    return await repository.get(**filters)


async def seed(widgets: WidgetRepository) -> None:
    await widgets.store(Widget(name="sprocket", color="red"))
    await widgets.store(Widget(name="gear", color="red"))
    await widgets.store(Widget(name="bolt", color="blue"))
    await widgets.store(Widget(name="washer", color=None))


# --- get(): filtering rows


async def test_get_without_filters_returns_every_row(
    widgets: WidgetRepository,
) -> None:
    await seed(widgets)

    assert len(await find(widgets)) == 4


async def test_get_filters_by_a_column(widgets: WidgetRepository) -> None:
    await seed(widgets)

    names = {widget.name for widget in await find(widgets, color="red")}

    assert names == {"sprocket", "gear"}


async def test_get_combines_filters_with_and(widgets: WidgetRepository) -> None:
    await seed(widgets)

    found = await find(widgets, color="red", name="gear")

    assert [widget.name for widget in found] == ["gear"]


async def test_get_returns_nothing_when_no_row_matches(
    widgets: WidgetRepository,
) -> None:
    await seed(widgets)

    assert len(await find(widgets, color="green")) == 0


async def test_get_with_none_matches_null_values(
    widgets: WidgetRepository,
) -> None:
    await seed(widgets)

    found = await find(widgets, color=None)

    assert [widget.name for widget in found] == ["washer"]


async def test_get_with_an_unknown_column_raises(
    widgets: WidgetRepository,
) -> None:
    with pytest.raises(InvalidRequestError):
        await find(widgets, colour="red")  # typo on purpose


async def test_get_results_are_readable_after_the_session_closed(
    widgets: WidgetRepository,
) -> None:
    await seed(widgets)

    found = await find(widgets, name="bolt")

    # expire_on_commit=False: no DetachedInstanceError here
    assert found[0].color == "blue"


# --- get_one(): lookup by primary key


async def test_get_one_finds_a_row_by_integer_key(
    widgets: WidgetRepository,
) -> None:
    stored = await widgets.store(Widget(name="sprocket", color="red"))

    found = await widgets.get_one(stored.id)

    assert found is not None
    assert found.name == "sprocket"


async def test_get_one_finds_a_row_by_string_key(
    gadgets: GadgetRepository,
) -> None:
    await gadgets.store(Gadget(code="g-1", label="first"))

    found = await gadgets.get_one("g-1")

    assert found is not None
    assert found.label == "first"


async def test_get_one_returns_none_for_a_missing_key(
    widgets: WidgetRepository,
    gadgets: GadgetRepository,
) -> None:
    assert await widgets.get_one(999) is None
    assert await gadgets.get_one("nope") is None


# --- store(): insert or update by primary key


async def test_store_inserts_a_new_row_and_assigns_a_key(
    widgets: WidgetRepository,
    database: SqliteDatabase,
) -> None:
    stored = await widgets.store(Widget(name="sprocket", color="red"))

    assert stored.id is not None
    assert stored.name == "sprocket"  # readable after the session closed
    assert await count_rows(database, Widget) == 1


async def test_store_returns_a_copy_and_leaves_the_argument_untouched(
    widgets: WidgetRepository,
) -> None:
    original = Widget(name="sprocket", color="red")

    stored = await widgets.store(original)

    assert stored is not original
    assert original.id is None  # the key lands on the returned object


async def test_store_updates_an_existing_row_without_duplicating_it(
    widgets: WidgetRepository,
    database: SqliteDatabase,
) -> None:
    stored = await widgets.store(Widget(name="sprocket", color="red"))

    await widgets.store(Widget(id=stored.id, name="cog", color="red"))

    assert await count_rows(database, Widget) == 1
    updated = await widgets.get_one(stored.id)
    assert updated is not None
    assert updated.name == "cog"


async def test_store_inserts_then_updates_with_a_string_key(
    gadgets: GadgetRepository,
    database: SqliteDatabase,
) -> None:
    await gadgets.store(Gadget(code="g-1", label="first"))
    await gadgets.store(Gadget(code="g-1", label="renamed"))

    assert await count_rows(database, Gadget) == 1
    found = await gadgets.get_one("g-1")
    assert found is not None
    assert found.label == "renamed"


async def test_store_keeps_stored_values_for_attributes_that_were_not_set(
    widgets: WidgetRepository,
) -> None:
    stored = await widgets.store(Widget(name="sprocket", color="red"))

    await widgets.store(Widget(id=stored.id, name="cog"))  # color not mentioned

    found = await widgets.get_one(stored.id)
    assert found is not None
    assert found.color == "red"


async def test_store_overwrites_a_value_with_an_explicit_none(
    widgets: WidgetRepository,
) -> None:
    stored = await widgets.store(Widget(name="sprocket", color="red"))

    await widgets.store(Widget(id=stored.id, name="cog", color=None))

    found = await widgets.get_one(stored.id)
    assert found is not None
    assert found.color is None


async def test_store_that_violates_a_constraint_raises_and_persists_nothing(
    widgets: WidgetRepository,
    database: SqliteDatabase,
) -> None:
    with pytest.raises(IntegrityError):
        await widgets.store(Widget(name=None, color="red"))  # name is NOT NULL

    assert await count_rows(database, Widget) == 0

    # and the database is still usable afterwards
    await widgets.store(Widget(name="ok", color=None))
    assert await count_rows(database, Widget) == 1


# --- delete()


async def test_delete_removes_the_row(
    widgets: WidgetRepository,
    database: SqliteDatabase,
) -> None:
    stored = await widgets.store(Widget(name="sprocket", color="red"))

    assert await widgets.delete(stored) is True

    assert await widgets.get_one(stored.id) is None
    assert await count_rows(database, Widget) == 0


async def test_delete_leaves_other_rows_alone(
    widgets: WidgetRepository,
    database: SqliteDatabase,
) -> None:
    await seed(widgets)
    victim = (await find(widgets, name="bolt"))[0]

    await widgets.delete(victim)

    assert await count_rows(database, Widget) == 3
    assert "bolt" not in {widget.name for widget in await find(widgets)}


# to do
# async def test_delete_of_a_never_stored_object_persists_nothing(
#     widgets: WidgetRepository,
#     database: SqliteDatabase,
# ) -> None:
#     # Repository.delete() merges before deleting, so an object that was never
#     # stored is attached to the session and then removed from it again: no row
#     # ever reaches the database.
#     await widgets.delete(Widget(name="ghost", color=None))
#
#     assert await count_rows(database, Widget) == 0


# --- persistence and wiring


async def test_data_survives_reopening_the_database(
    database: SqliteDatabase,
    widgets: WidgetRepository,
    db_path: Path,
    alembic_config: AlembicConfig,
) -> None:
    stored = await widgets.store(Widget(name="persistent", color=None))
    stored_id = stored.id

    await database.close()

    reopened = SqliteDatabase(path=db_path, alembic_config=alembic_config)
    try:
        found = await WidgetRepository(database=reopened).get_one(stored_id)

        assert found is not None
        assert found.name == "persistent"
    finally:
        await reopened.close()


async def test_each_project_repository_is_bound_to_its_model(
    database: SqliteDatabase,
) -> None:
    di = Di()
    di.database.override(providers.Object(database))
    di.wire(packages=["repositories"])

    try:
        repositories = di.repositories()

        assert repositories.account().model is Account
        assert repositories.track().model is Track
        assert repositories.user().model is User
    finally:
        di.unwire()
