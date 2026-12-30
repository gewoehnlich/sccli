from __future__ import annotations

from textual.reactive import Reactive, reactive
from textual.widget import Widget
from textual.widgets import Static

from ui.components.statics.track_title import TrackTitle
from ui.components.statics.track_username import TrackUsername
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.track import Track
    from textual.app import ComposeResult


class TrackMetadata(Widget):
    DEFAULT_CSS = """
        TrackMetadata {
            width: 100%;
            height: auto;
            layout: horizontal;

            & > TrackUsername {
                width: auto;
                padding: 0 1 0 0;
            }

            & > #track-metadata-separator {
                width: auto;
                height: auto;
                padding: 0 1 0 0;
            }

            & > TrackTitle {
                width: 1fr;
            }
        }

    """

    current_track: Reactive[Track | None] = reactive(None)

    username: Reactive[str] = reactive("")
    title: Reactive[str] = reactive("")

    def compose(self) -> ComposeResult:
        yield TrackUsername().data_bind(
            username=TrackMetadata.username,
        )

        yield Static(id="track-metadata-separator")

        yield TrackTitle().data_bind(
            title=TrackMetadata.title,
        )

    def on_mount(self) -> None:
        separator = self.query_one("#track-metadata-separator")
        separator.update(content="-")

    def watch_current_track(self, track: Track | None) -> None:
        if track is None:
            self.username = ""
            self.title = ""

            return

        self.username = track.user.username
        self.title = track.title
