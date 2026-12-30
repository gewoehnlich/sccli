from __future__ import annotations

from core.repository import Repository
from models.account import Account
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.database import Database


class AccountRepository(Repository[Account]):
    model = Account

    def __init__(self, database: Database) -> None:
        super().__init__(database=database)
