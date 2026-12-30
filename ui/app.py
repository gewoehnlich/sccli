from __future__ import annotations

from dependency_injector.wiring import Provide, inject
from textual.app import App as BaseApp, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.reactive import Reactive, reactive
from textual.widgets import Footer, Header

from core.di import Di
from ui.widgets.music_player_control_bar import MusicPlayerControlBar
from ui.widgets.shell import Shell
from ui.widgets.track_list import TrackList
from ui.widgets.track_view import TrackView
from ui.widgets.user_view import UserView
from values.playlist import Playlist
from typing import TYPE_CHECKING
from core.logger import Logger
from repositories.track_repository import TrackRepository
from repositories.user_repository import UserRepository

if TYPE_CHECKING:
    from ui.events.view_selected import ViewSelected
    from ui.events.track_selected import TrackSelected
    from ui.events.current_track_changed import CurrentTrackChanged
    from models.user import User
    from models.track import Track
    from textual.widget import Widget


class App(BaseApp[None]):
    TITLE = "sccli"

    playlist: Reactive[Playlist] = reactive(Playlist(tracks=()))
    current_track: Reactive[Track | None] = reactive(None, layout=True)

    selected_user: Reactive[User | None] = reactive(None)

    selected_view: Reactive[Widget | None] = reactive(None)

    @inject
    def __init__(
        self,
        logger: Logger = Provide[Di.logger],
        track_repository: TrackRepository = Provide[Di.repositories().track],
        user_repository: UserRepository = Provide[Di.repositories().user],
    ) -> None:
        super().__init__()

        self.logger: Logger = logger
        self.track_repository: TrackRepository = track_repository
        self.user_repository: UserRepository = user_repository

    def compose(self) -> ComposeResult:
        yield Header(id="header", show_clock=True)

        with Vertical(id="app"):
            with Horizontal(id="main"):
                with Vertical(id="left-side"):
                    with Container(id="view-container"):
                        yield TrackView().data_bind(
                            track=App.current_track,
                        )
                        yield UserView().data_bind(
                            user=self.__class__.selected_user,
                        )

                    yield Shell().data_bind(
                        current_track=App.current_track,
                    )

                with Container(id="right-side"):
                    yield TrackList().data_bind(
                        playlist=App.playlist,
                    )

            with Container(id="bottom-side"):
                yield MusicPlayerControlBar().data_bind(
                    playlist=App.playlist,
                    current_track=App.current_track,
                )

        yield Footer(id="footer")

    def css(self) -> None:
        main = self.query_one(selector="#main", expect_type=Horizontal)
        main.styles.height = "1fr"

        self.query_one(selector="#left-side", expect_type=Vertical)

        view_container = self.query_one(
            selector="#view-container",
            expect_type=Container,
        )
        view_container.styles.width = "100%"
        view_container.styles.height = "1fr"
        view_container.styles.padding = (1, 2, 1, 2)

        right_side = self.query_one(
            selector="#right-side",
            expect_type=Container,
        )
        right_side.styles.width = "40%"

        shell = self.query_one(Shell)
        shell.styles.max_width = "100%"
        shell.styles.height = "40%"

        track_list = self.query_one(TrackList)
        track_list.styles.max_width = "100%"
        track_list.styles.height = "100%"

        bottom = self.query_one(selector="#bottom-side", expect_type=Container)
        bottom.styles.height = "auto"

    async def on_mount(self) -> None:
        self.css()

        self.theme = "rose-pine"

        shell = self.query_one(Shell)

        self.logger.attach_sink(shell.write)

        self.playlist = Playlist(
            tracks=await self.track_repository.get(),
        )

        if len(self.playlist) > 0:
            self.current_track = self.playlist.random()

        self.selected_view = self.query_one(TrackView)

    async def on_track_selected(self, event: TrackSelected) -> None:
        event.stop()
        track = self.playlist.select(index=event.index)
        await self.query_one(MusicPlayerControlBar).play(track)

    async def on_current_track_changed(
        self,
        event: CurrentTrackChanged,
    ) -> None:
        self.current_track = event.track

    async def on_view_selected(self, event: ViewSelected) -> None:
        self.selected_view = self.query_one(event.view)

        if event.username:
            self.selected_user = (
                await self.user_repository.get(username=event.username)
            )[0]
        else:
            self.selected_user = None

    def watch_selected_view(self, selected_view: Widget | None) -> None:
        view_container: Container = self.query_one(
            selector="#view-container",
            expect_type=Container,
        )

        for child in view_container.children:
            child.display = False

        if selected_view:
            selected_view.display = True
