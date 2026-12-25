from typing import Any

from textual.message import Message
from textual.reactive import Reactive, reactive

from ui.components.buttons.music_player_button import MusicPlayerButton


class LikeTrackButton(MusicPlayerButton):
    is_liked: Reactive[bool] = reactive(False)

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)

    def on_button_pressed(self) -> None:
        self.post_message(LikeTrackButtonPressed())

    def watch_is_liked(self, is_liked: bool) -> None:
        self.label = "🤍" if is_liked else "🩷"
        self.set_class(is_liked, "-success")


class LikeTrackButtonPressed(Message):
    ...
