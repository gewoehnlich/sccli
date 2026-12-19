from textual.reactive import Reactive, reactive
from textual.widgets import Static


class TrackTitle(Static):
    DEFAULT_CSS = """
        TrackTitle {
            width: 100%;
            height: auto;
        }
    """

    title: Reactive[str] = reactive("")

    def watch_title(self) -> None:
        self.update(self.title)
