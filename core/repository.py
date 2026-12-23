import asyncio
from collections.abc import Awaitable, Callable, Sequence
from functools import wraps
from typing import Any, Concatenate

from sqlalchemy import select

from core.database import Database
from core.model import Model


class Repository[ModelT: Model]:
    model: type[ModelT]

    def __init__(self, database: Database) -> None:
        self._database: Database = database
        self._write_lock: asyncio.Lock = asyncio.Lock()

    @staticmethod
    def _lock[**P, R](
        method: Callable[Concatenate[Repository[Any], P], Awaitable[R]],
    ) -> Callable[Concatenate[Repository[Any], P], Awaitable[R]]:
        @wraps(method)
        async def wrapper(
            self: Repository[Any], *args: P.args, **kwargs: P.kwargs
        ) -> R:
            async with self._write_lock:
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
