from __future__ import annotations

from textual.message import Message

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.track import Track


class CurrentTrackChanged(Message):
    def __init__(self, track: Track) -> None:
        self.track = track

        super().__init__()
