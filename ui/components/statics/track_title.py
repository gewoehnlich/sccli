from textual.reactive import Reactive, reactive
from textual.widgets import Static

from ui.events.view_selected import ViewSelected


class TrackTitle(Static):
    DEFAULT_CSS = """
        TrackTitle {
            width: auto;
            height: auto;
        }
    """

    title: Reactive[str] = reactive("")

    def watch_title(self) -> None:
        self.update(self.title)

    def on_click(self) -> None:
        self.post_message(
            message=ViewSelected(
                view="TrackView",
            ),
        )
