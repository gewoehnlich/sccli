from textual.app import ComposeResult
from textual.reactive import Reactive, reactive
from textual.widget import Widget

from models.track import Track
from ui.components.statics.track_title import TrackTitle
from ui.components.statics.track_username import TrackUsername


class TrackMetadata(Widget):
    DEFAULT_CSS = """
        TrackMetadata {
            width: 100%;
            height: auto;

            & > TrackUsername {
                width: 100%;
                margin: 0 0 0 1;
                text_align: center;
            }

            & > TrackTitle {
                width: 100%;
                margin: 0 0 0 1;
                text_align: center;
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

        yield TrackTitle().data_bind(
            title=TrackMetadata.title,
        )

    def watch_current_track(self, track: Track | None) -> None:
        if track is None:
            self.username = ""
            self.title = ""

            return

        self.username = track.user.username
        self.title = track.title
