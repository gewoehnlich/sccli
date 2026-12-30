from __future__ import annotations

from core.repository import Repository
from models.user import User
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.database import Database


class UserRepository(Repository[User]):
    model = User

    def __init__(self, database: Database) -> None:
        super().__init__(database=database)
