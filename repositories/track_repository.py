from __future__ import annotations

from core.repository import Repository
from models.track import Track
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.database import Database


class TrackRepository(Repository[Track]):
    model = Track

    def __init__(self, database: Database) -> None:
        super().__init__(database=database)
