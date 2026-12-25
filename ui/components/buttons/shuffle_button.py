from typing import Any

from textual.message import Message
from textual.reactive import Reactive, reactive

from ui.components.buttons.music_player_button import MusicPlayerButton


class ShuffleButton(MusicPlayerButton):
    is_shuffled: Reactive[bool] = reactive(False)

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)

        self.label = "🔀"

    def on_button_pressed(self) -> None:
        self.post_message(ShuffleButtonPressed())

    def watch_is_shuffled(self, is_shuffled: bool) -> None:
        self.set_class(is_shuffled, "-success")


class ShuffleButtonPressed(Message):
    ...
