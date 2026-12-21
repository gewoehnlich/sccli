from typing import Any

from textual.reactive import Reactive, reactive

from ui.components.buttons.music_player_button import MusicPlayerButton
from ui.events.follow_user_button_pressed import FollowUserButtonPressed


class FollowUserButton(MusicPlayerButton):
    DEFAULT_CSS = """
        FollowUserButton {
            color: $text;
        }

        FollowUserButton.-active {
            color: $success;
            background: $surface;
        }
    """

    is_following: Reactive[bool] = reactive(False)

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)

        self.label = "♙"

    def on_button_pressed(self) -> None:
        self.post_message(FollowUserButtonPressed())

    def watch_is_following(self, is_following: bool) -> None:
        self.set_class(is_following, "-active")
