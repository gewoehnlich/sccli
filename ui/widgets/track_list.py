from collections.abc import Sequence
from typing import Any, Callable

from dependency_injector.wiring import Provide, inject
from textual import events
from textual.reactive import Reactive, reactive
from textual.widgets import DataTable
from textual.widgets.data_table import Column

from core.di_container import DiContainer
from core.logger import Logger
from models.track import Track
from repositories.user_repository import UserRepository
from ui.events.track_selected import TrackSelected
from values.playlist import Playlist


class TrackList(DataTable[None]):
    COLUMNS: dict[str, Callable[[Track], Any]] = {
        "username": lambda track: track.user.username,
        "title": lambda track: track.title,
        "duration": lambda track: track.formatted_duration,
        "likes": lambda track: track.favoritings_count,
        "plays": lambda track: track.playback_count,
        "created_at": lambda track: track.created_at.split(" ")[0],
    }

    g_pressed_before: bool = False
    number: int | None = None

    playlist: Reactive[Playlist] = reactive(Playlist(tracks=()))

    @inject
    def __init__(
        self,
        logger: Logger = Provide[DiContainer.logger],
        user_repository: UserRepository = Provide[
            DiContainer.repositories().user
        ],
    ) -> None:
        super().__init__()

        self.logger: Logger = logger
        self.user_repository: UserRepository = user_repository

    def on_resize(self, event: events.Resize) -> None:
        self.css()

    def on_mount(self) -> None:
        self.css()

    def css(self) -> None:
        self.cursor_type = "row"
        self.zebra_stripes = True

        if not self.columns:
            return

        FLEX_COLUMN_FRACTIONS: dict[str, int] = {"username": 1, "title": 2}

        flex_columns: list[tuple[Column, int]] = []
        auto_columns: list[Column] = []

        for column in self.columns.values():
            weight = FLEX_COLUMN_FRACTIONS.get(column.label.plain)

            if weight is not None:
                flex_columns.append((column, weight))
            else:
                auto_columns.append(column)

        for column in auto_columns:
            column.auto_width = True

        auto_columns_total_width: int = sum(
            column.get_render_width(self) for column in auto_columns
        )

        flex_padding: int = len(FLEX_COLUMN_FRACTIONS) * self.cell_padding * len(flex_columns)

        available_width: int = max(
            0,
            self.scrollable_content_region.width - auto_columns_total_width - flex_padding,
        )

        total_weight: int = sum(weight for _, weight in flex_columns)

        remaining_width: int = available_width
        for column, weight in flex_columns:
            width: int = available_width * weight // total_weight
            remaining_width -= width

            column.auto_width = False
            column.width = width

        self._require_update_dimensions = True

        self.notify_style_update()

    def watch_playlist(self) -> None:
        self.columns = {}
        self.rows = {}

        self.add_columns(*self.COLUMNS.keys())
        self.add_rows(self.formatted_tracks())

        self.call_after_refresh(self.css)

    def formatted_tracks(self) -> list[tuple[Any, ...]]:
        return [
            tuple(getter(track) for getter in self.COLUMNS.values())
            for track in self.playlist.tracks
        ]

    def on_key(self, event: events.Key) -> None:
        if event.key != "g":
            self.g_pressed_before = False

        if not event.key.isnumeric():
            if event.key != "G":
                self.number = None
        else:
            if self.number is None:
                self.number = 0

            self.number *= 10
            self.number += int(event.key)
            self.number = max(self.number, 0)
            self.number = min(self.number, self.row_count - 1)

        match event.key:
            case "h":
                self.move_cursor(column=self.cursor_column - 1)
            case "j":
                self.move_cursor(row=self.cursor_row + 1)
            case "k":
                self.move_cursor(row=self.cursor_row - 1)
            case "l":
                self.move_cursor(column=self.cursor_column + 1)
            case "g":
                if not self.g_pressed_before:
                    self.g_pressed_before = True

                    return None

                self.move_cursor(row=0)

            case "G":
                self.move_cursor(
                    row=self.number
                    if self.number is not None
                    else self.row_count - 1
                )
            case "H":
                self.move_cursor(column=0)
            case "L":
                self.move_cursor(column=len(self.columns) - 1)

            case _:
                return None

    def on_data_table_row_selected(
        self,
        event: DataTable.RowSelected,
    ) -> None:
        self.post_message(
            message=TrackSelected(
                index=event.cursor_row,
            ),
        )
