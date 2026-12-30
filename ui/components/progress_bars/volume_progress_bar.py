from __future__ import annotations

from typing import Any, TYPE_CHECKING

from textual.reactive import Reactive, reactive
from textual.widgets import ProgressBar

from ui.events.volume_changed import VolumeChanged

if TYPE_CHECKING:
    from textual import events


class VolumeProgressBar(ProgressBar):
    DEFAULT_CSS = """
        VolumeProgressBar {
            width: 100%;
        }

        VolumeProgressBar Bar {
            width: 100%;
        }
    """

    volume: Reactive[int | None] = reactive(None)

    def __init__(
        self,
        max_volume: int = 100,
        **kwargs: Any,
    ) -> None:
        self._max_volume: int = max_volume

        super().__init__(
            total=self._max_volume,
            show_eta=False,
            show_percentage=False,
            id="volume-progress-bar",
            **kwargs,
        )

    def watch_volume(self, volume: int | None) -> None:
        self.progress = volume or 0

    def on_click(self, event: events.Click) -> None:
        event.stop()

        ratio = event.x / max(self.size.width - 1, 1)
        ratio = min(max(ratio, 0.0), 1.0)

        volume: int = int(ratio * self._max_volume)

        self.post_message(
            message=VolumeChanged(
                volume=volume,
            ),
        )
