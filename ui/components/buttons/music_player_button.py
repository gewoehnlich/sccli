from textual.widgets import Button


class MusicPlayerButton(Button):
    DEFAULT_CSS = """
        MusicPlayerButton {
            min-width: 7;
            width: 12;
            max-width: 16;
            border-right: block $surface-lighten-1;
        }
    """
