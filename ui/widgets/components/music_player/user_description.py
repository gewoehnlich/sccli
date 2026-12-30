from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.reactive import Reactive, reactive
from textual.widget import Widget
from textual.widgets import Static

from models.user import User


class UserDescription(Widget):
    user: Reactive[User | None] = reactive(None)

    def compose(self) -> ComposeResult:
        yield Static()

    async def watch_user(self, user: User | None) -> None:
        static = self.query_one(Static)

        if not user:
            static.update(content="")

            return

        static.update(content=str(user.description))
