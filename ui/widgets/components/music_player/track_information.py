from __future__ import annotations

from textual.widgets import Static
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from textual.app import ComposeResult


class TrackInformation:
    def compose(self) -> ComposeResult:
        yield Static()
