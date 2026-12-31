from __future__ import annotations

from core.repository import Repository
from models.track import Track


class TrackRepository(Repository[Track]):
    model = Track
