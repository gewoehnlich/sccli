from textual.reactive import Reactive, reactive
from textual.widgets import Static

from ui.events.view_selected import ViewSelected


class TrackUsername(Static):
    DEFAULT_CSS = """
        TrackUsername {
            width: auto;
            height: auto;
            color: $primary;
        }
    """

    username: Reactive[str] = reactive("")

    def watch_username(self, username: str) -> None:
        self.update(content=username)

    def on_click(self) -> None:
        self.post_message(
            message=ViewSelected(
                view="UserView",
                username=self.username,
            ),
        )
