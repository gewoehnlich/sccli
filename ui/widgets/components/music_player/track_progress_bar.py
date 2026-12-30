from __future__ import annotations

from textual.reactive import Reactive, reactive
from textual.widget import Widget

from ui.components.progress_bars.track_progress_bar import TrackProgressBar
from ui.components.statics.track_current_time import TrackCurrentTime
from ui.components.statics.track_total_time import TrackTotalTime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from textual.app import ComposeResult


class TrackProgressBarComponent(Widget):
    DEFAULT_CSS = """
        TrackProgressBarComponent {
            layout: horizontal;
            width: 100%;
            height: auto;
        }

        TrackCurrentTime {
            width: auto;
            margin: 0 1 0 0;
        }

        TrackProgressBar {
            width: 1fr;
        }

        TrackTotalTime {
            width: auto;
            margin: 0 0 0 1;
        }
    """

    current_track_playtime: Reactive[int] = reactive(0)
    current_track_duration: Reactive[int] = reactive(0)

    def compose(self) -> ComposeResult:
        yield TrackCurrentTime().data_bind(
            seconds=TrackProgressBarComponent.current_track_playtime,
        )

        yield TrackProgressBar().data_bind(
            current_track_playtime=TrackProgressBarComponent.current_track_playtime,
            current_track_duration=TrackProgressBarComponent.current_track_duration,
        )

        yield TrackTotalTime().data_bind(
            seconds=TrackProgressBarComponent.current_track_duration,
        )
