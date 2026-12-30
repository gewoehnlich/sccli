from __future__ import annotations

from core.repository import Repository
from models.setting import Setting
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.database import Database


class SettingRepository(Repository[Setting]):
    model = Setting

    def __init__(self, database: Database) -> None:
        super().__init__(database=database)
