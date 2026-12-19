from textual.reactive import Reactive, reactive
from textual.widgets import Static


class TrackUsername(Static):
    DEFAULT_CSS = """
        TrackUsername {
            width: 100%;
            height: auto;
        }
    """

    username: Reactive[str] = reactive("")

    def watch_username(self, username: str) -> None:
        self.update(content=username)
