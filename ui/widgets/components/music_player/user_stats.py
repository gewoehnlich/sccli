from __future__ import annotations

from textual.containers import Horizontal, Vertical
from textual.reactive import Reactive, reactive
from textual.widget import Widget
from textual.widgets import Static

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.user import User
    from textual.app import ComposeResult


class UserStats(Widget):
    STATS: dict[str, str] = {
        "followers": "followers_count",
        "followings": "followings_count",
        "tracks": "track_count",
    }

    user: Reactive[User | None] = reactive(None)

    def compose(self) -> ComposeResult:
        with Horizontal(id="user-stats-container"):
            for stat in self.STATS:
                with Vertical(id=f"{stat}-stat"):
                    yield Static(stat, id=f"{stat}-stat-label")
                    yield Static(id=f"{stat}-stat-count")

    async def watch_user(self, user: User | None) -> None:
        if not user:
            return

        for stat, attr in self.STATS.items():
            self.query_one(
                selector=f"#{stat}-stat-count",
                expect_type=Static,
            ).update(content=str(getattr(user, attr)))
