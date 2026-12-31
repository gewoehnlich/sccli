from __future__ import annotations

from core.repository import Repository
from models.image import Image


class ImageRepository(Repository[Image]):
    model = Image
