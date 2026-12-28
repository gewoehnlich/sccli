from dependency_injector.wiring import Provide, inject
from textual import events
from textual.app import ComposeResult
from textual.containers import Center, Container, Horizontal, Vertical
from textual.reactive import Reactive, reactive
from textual.widget import Widget

from core.di_container import DiContainer
from core.logger import Logger
from core.player import Player
from di.actions_container import ActionsContainer
from models.track import Track
from ui.components.buttons.pause_button import PauseButton
from ui.components.buttons.play_button import PlayButton
from ui.components.statics.track_title import TrackTitle
from ui.components.statics.track_username import TrackUsername
from ui.events.current_track_changed import CurrentTrackChanged
from ui.events.track_current_playtime_changed import TrackCurrentPlaytimeChanged
from ui.widgets.components.music_player.buttons import (
    MusicPlayerButtonsComponent,
)
from ui.widgets.components.music_player.image import Image
from ui.widgets.components.music_player.track_metadata import TrackMetadata
from ui.widgets.components.music_player.track_progress_bar import (
    TrackProgressBarComponent,
)
from ui.widgets.components.music_player.volume_slider import VolumeSlider
from values.playlist import Playlist


class TrackView(Widget):
    DEFAULT_CSS = """
        TrackView {
            width: auto;
            height: auto;
        }

        #track-view-container {
            height: 23;
            width: 100%;
            margin: 0 0 1 0;
        }

        #left-side {
            height: auto;
            width: 1fr;
        }

        #left-top-side {
            height: auto;
            width: 100%;
            padding: 0 0 1 0;
        }

        #right-side {
            width: 50;
            height: 23;
            margin: 0 0 0 2;
        }

        #playback-control-buttons {
            width: auto;
            height: auto;
            padding: 0 2 0 0;
        }

        #track-metadata {
            height: 3;
            width: 1fr;

            & > TrackTitle {
                height: auto;
                width: auto;
                padding: 0 0 1 0;
            }

            & > TrackUsername {
                height: 1;
                width: auto;
                padding: 0;
            }
        }
    """

    track: Reactive[Track | None] = reactive(None)

    is_playing: Reactive[bool] = reactive(False)

    current_track_playtime: Reactive[int] = reactive(0)
    current_track_duration: Reactive[int] = reactive(0)

    title: Reactive[str | None] = reactive("")
    username: Reactive[str | None] = reactive("")

    @inject
    def __init__(
        self,
        player: Player = Provide[DiContainer.player],
        actions: ActionsContainer = Provide[DiContainer.actions],
        logger: Logger = Provide[DiContainer.logger],
    ) -> None:
        self.player: Player = player
        self.actions: ActionsContainer = actions
        self.logger: Logger = logger

        super().__init__()

    def compose(self) -> ComposeResult:
        with Horizontal(id="track-view-container"):
            with Vertical(id="left-side"):
                with Horizontal(id="left-top-side"):
                    with Container(id="playback-control-buttons"):
                        yield PlayButton()
                        yield PauseButton()

                    with Container(id="track-metadata"):
                        yield TrackTitle().data_bind(
                            title=self.__class__.title,
                        )
                        yield TrackUsername().data_bind(
                            username=self.__class__.username,
                        )

                yield TrackProgressBarComponent().data_bind(
                    current_track_playtime=self.__class__.current_track_playtime,
                    current_track_duration=self.__class__.current_track_duration,
                )

            with Container(id="right-side"):
                yield Image(id="track-view-image")

    def on_resize(self, event: events.Resize) -> None:
        self.css()

    def on_mount(self) -> None:
        self.css()

        self.set_interval(1, self.update_current_track_info)

    def css(self) -> None:
        ...

    def update_current_track_info(self) -> None:
        self.current_track_playtime = self.player.get_current_track_playtime()
        self.current_track_duration = self.player.get_current_track_duration()

    async def play(self, track: Track) -> None:
        self.post_message(
            message=CurrentTrackChanged(
                track=track,
            )
        )

        self.current_track = track
        self.is_playing = True
        await self.actions.play_track().run(track=track)

    async def on_play_button_pressed(self) -> None:
        if not self.track:
            return 

        await self.play(track=self.track)

    def on_pause_button_pressed(self) -> None:
        self.is_playing = False

        self.player.stop()

    def on_track_current_playtime_changed(
        self, message: TrackCurrentPlaytimeChanged
    ) -> None:
        message.stop()

        if self.track is None:
            return

        self.player.update_current_track_playtime(
            playtime=message.playtime,
        )

    async def watch_track(self, track: Track | None) -> None:
        image = self.query_one(selector="#track-view-image", expect_type=Image)

        if track is None:
            image.show_default()

            self.title = ""
            self.username = ""

            return

        self.title = track.title
        self.username = track.user.username

        await image.load_artwork(track.artwork_url_large)

    def watch_is_playing(self) -> None:
        if self.is_playing:
            self.query_one(PlayButton).display = "none"
            self.query_one(PauseButton).display = "block"
        else:
            self.query_one(PlayButton).display = "block"
            self.query_one(PauseButton).display = "none"
