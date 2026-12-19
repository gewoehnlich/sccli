from dependency_injector.wiring import Provide, inject
from textual.app import ComposeResult
from textual.containers import Center, Container, Horizontal
from textual.reactive import Reactive, reactive
from textual.widget import Widget

from core.di_container import DiContainer
from core.player import Player
from di.actions_container import ActionsContainer
from models.track import Track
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


class MusicPlayer(Widget):
    DEFAULT_CSS = """
        MusicPlayer {
            align_horizontal: center;
        }

        #music-player-container {
            align_vertical: middle;
        }

        #music-player-container > * {
            padding: 0 0 1 0;
        }

        #music-player-container Image {
            width: 50;
            height: 23;
            align_horizontal: center;
        }

        #music-player-container MusicPlayerButtonsComponent {
            width: auto;
            align_horizontal: center;
        }

        #music-player-container TrackProgressBarComponent {
            width: auto;
            align_horizontal: center;
        }

        #music-player-footer {
            dock: bottom;
            width: 100%;
            height: auto;
        }

        #music-player-volume {
            height: auto;
            align_horizontal: right;
        }

        #music-player-volume VolumeSlider {
            width: auto;
            height: auto;
        }
    """

    playlist: Reactive[Playlist] = reactive(Playlist(tracks=()))
    current_track: Reactive[Track | None] = reactive(None)

    is_playing: Reactive[bool] = reactive(False)

    current_track_playtime: Reactive[int] = reactive(0)
    current_track_duration: Reactive[int] = reactive(0)

    @inject
    def __init__(
        self,
        player: Player = Provide[DiContainer.player],
        actions: ActionsContainer = Provide[DiContainer.actions],
    ) -> None:
        self.player: Player = player
        self.actions: ActionsContainer = actions

        super().__init__()

    def compose(self) -> ComposeResult:
        with Container(id="music-player-container"):
            with Center():
                yield Image()

            with Center():
                yield MusicPlayerButtonsComponent().data_bind(
                    is_playing=MusicPlayer.is_playing,
                )

            with Center():
                yield TrackMetadata().data_bind(
                    current_track=MusicPlayer.current_track,
                )

            with Center():
                yield TrackProgressBarComponent().data_bind(
                    current_track_playtime=MusicPlayer.current_track_playtime,
                    current_track_duration=MusicPlayer.current_track_duration,
                )

            with Horizontal(id="music-player-footer"):
                with Container(id="music-player-volume"):
                    yield VolumeSlider()

    def on_mount(self) -> None:
        self.set_interval(1, self.update_current_track_info)

        self.register_player_events()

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

    async def on_previous_track_button_pressed(self) -> None:
        await self.play(track=self.playlist.prev())

    async def on_play_button_pressed(self) -> None:
        track = self.playlist.current()

        if not track:
            return

        await self.play(track=track)

    def on_pause_button_pressed(self) -> None:
        self.is_playing = False

        self.player.stop()

    async def on_next_track_button_pressed(self) -> None:
        await self.play_next_track()

    def register_player_events(self) -> None:
        self.player.on_track_finished(
            self._on_track_finished,
        )

    def _on_track_finished(self) -> None:
        # runs on mpv's thread, so hand over to the UI thread
        self.app.call_from_thread(self.play_next_track)

    async def play_next_track(self) -> None:
        await self.play(track=self.playlist.next())

    def on_track_current_playtime_changed(
        self, message: TrackCurrentPlaytimeChanged
    ) -> None:
        message.stop()

        if self.playlist.current() is None:
            return

        self.player.update_current_track_playtime(
            playtime=message.playtime,
        )

    async def watch_current_track(self, track: Track | None) -> None:
        image = self.query_one(Image)

        if track is None:
            image.show_default()
            return

        await image.load_artwork(track.artwork_url_large)
