from typing import Any

from textual.message import Message
from textual.reactive import Reactive, reactive

from ui.components.buttons.music_player_button import MusicPlayerButton


class FollowUserButton(MusicPlayerButton):
    is_following: Reactive[bool] = reactive(False)

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)

        self.label = "👤+"

    def on_button_pressed(self) -> None:
        self.post_message(FollowUserButtonPressed())

    def watch_is_following(self, is_following: bool) -> None:
        self.label = "👤✓" if is_following else "👤+"

        self.set_class(is_following, "-success")


class FollowUserButtonPressed(Message):
    ...
