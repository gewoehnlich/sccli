from typing import Any

from textual.message import Message
from textual.reactive import Reactive, reactive

from ui.components.buttons.music_player_button import MusicPlayerButton


class RepeatButton(MusicPlayerButton):
    is_repeated: Reactive[bool] = reactive(False)

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)

        self.label = "🔁"

    def on_button_pressed(self) -> None:
        self.post_message(RepeatButtonPressed())

    def watch_is_repeated(self, is_repeated: bool) -> None:
        self.set_class(is_repeated, "-success")


class RepeatButtonPressed(Message):
    ...
