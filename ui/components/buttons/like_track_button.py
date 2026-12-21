from typing import Any

from textual.reactive import Reactive, reactive

from ui.components.buttons.music_player_button import MusicPlayerButton
from ui.events.like_track_button_pressed import LikeTrackButtonPressed


class LikeTrackButton(MusicPlayerButton):
    DEFAULT_CSS = """
        LikeButton {
            color: $text;
        }

        LikeButton.-active {
            color: $success;
            background: $surface;
        }
    """

    is_liked: Reactive[bool] = reactive(False)

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)

        self.label = "♥"

    def on_button_pressed(self) -> None:
        self.post_message(LikeTrackButtonPressed())

    def watch_is_liked(self, is_liked: bool) -> None:
        self.set_class(is_liked, "-active")
