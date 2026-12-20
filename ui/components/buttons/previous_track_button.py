from typing import Any

from ui.components.buttons.music_player_button import MusicPlayerButton
from ui.events.previous_track_button_pressed import PreviousTrackButtonPressed


class PreviousTrackButton(MusicPlayerButton):
    # DEFAULT_CSS = """
    #     PreviousTrackButton {
    #         min-width: 9;
    #         width: auto;
    #         height: 3;
    #         padding: 0;
    #         line-pad: 2;
    #     }
    # """
    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)

        self.label = "|<"

    def on_button_pressed(self) -> None:
        self.post_message(PreviousTrackButtonPressed())
