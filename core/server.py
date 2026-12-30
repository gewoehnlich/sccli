from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from values.callback_result import CallbackResult


@dataclass(slots=True, kw_only=True, frozen=True)
class Server(ABC):
    host: str
    port: int
    path: str

    @abstractmethod
    async def start(self) -> None: ...

    @abstractmethod
    async def wait_for_callback(self, timeout: float) -> CallbackResult: ...

    @abstractmethod
    async def stop(self) -> None: ...
