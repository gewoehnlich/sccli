from typing import Any

from textual.reactive import Reactive, reactive

from ui.components.buttons.music_player_button import MusicPlayerButton
from ui.events.repeat_button_pressed import RepeatButtonPressed


class RepeatButton(MusicPlayerButton):
    DEFAULT_CSS = """
        RepeatButton {
            color: $text;
        }

        RepeatButton.-active {
            color: $success;
            background: $surface;
        }
    """

    is_repeated: Reactive[bool] = reactive(False)

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)

        self.label = "⟳"

    def on_button_pressed(self) -> None:
        self.post_message(RepeatButtonPressed())

    def watch_is_repeated(self, is_repeated: bool) -> None:
        self.set_class(is_repeated, "-active")
