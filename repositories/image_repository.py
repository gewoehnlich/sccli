from __future__ import annotations

from core.repository import Repository
from models.image import Image
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.database import Database


class ImageRepository(Repository[Image]):
    model = Image

    def __init__(self, database: Database) -> None:
        super().__init__(database=database)
