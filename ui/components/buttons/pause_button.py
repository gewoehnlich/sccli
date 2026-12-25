from typing import Any

from textual.message import Message

from ui.components.buttons.music_player_button import MusicPlayerButton


class PauseButton(MusicPlayerButton):
    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)

        self.label = "||"

    def on_button_pressed(self) -> None:
        self.post_message(PauseButtonPressed())


class PauseButtonPressed(Message):
    ...
