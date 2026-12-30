from __future__ import annotations

from textual.reactive import Reactive, reactive
from textual.widget import Widget
from textual.widgets import Static

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.user import User
    from textual.app import ComposeResult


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
