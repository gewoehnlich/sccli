from textual.message import Message


class ViewSelected(Message):
    def __init__(self, view: str, username: str | None = None) -> None:
        super().__init__()

        self.view = view
        self.username = username
