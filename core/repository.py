from __future__ import annotations

from functools import wraps
from typing import Any, Concatenate, TYPE_CHECKING

from dependency_injector.wiring import Provide, inject
from sqlalchemy import select

from core.database import Database
from core.model import Model

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable, Sequence


class Repository[ModelT: Model]:
    model: type[ModelT]

    @inject
    def __init__(self, database: Database = Provide["database"]) -> None:
        self._database: Database = database

    @staticmethod
    def _lock[**P, R](
        method: Callable[Concatenate[Repository[Any], P], Awaitable[R]],
    ) -> Callable[Concatenate[Repository[Any], P], Awaitable[R]]:
        @wraps(method)
        async def wrapper(
            self: Repository[Any],
            *args: P.args,
            **kwargs: P.kwargs,
        ) -> R:
            async with self._database.write_lock:
                return await method(self, *args, **kwargs)

        return wrapper

    async def get(self, **kwargs: dict[str, Any]) -> Sequence[ModelT]:
        async with self._database.session() as session:
            stmt = select(self.model).filter_by(**kwargs)

            result = await session.execute(stmt)

            return result.scalars().all()

    async def get_one(self, primary_key: str | int) -> ModelT | None:
        async with self._database.session() as session:
            return await session.get(self.model, primary_key)

    @_lock
    async def store(self, model: ModelT) -> ModelT:
        async with self._database.session() as session:
            merged = await session.merge(model)
            await session.flush()

            return merged

    @_lock
    async def store_many(self, models: Sequence[ModelT]) -> None:
        async with self._database.session() as session:
            for model in models:
                await session.merge(model)

    @_lock
    async def delete(self, model: ModelT) -> bool:
        async with self._database.session() as session:
            attached = await session.merge(model)
            await session.delete(attached)

            return True
