from dependency_injector.wiring import Provide, inject
from textual.app import ComposeResult
from textual.containers import Center, Container, Horizontal, Vertical
from textual.reactive import Reactive, reactive
from textual.widget import Widget

from core.di_container import DiContainer
from core.player import Player
from di.actions_container import ActionsContainer
from models.track import Track
from ui.components.buttons.repeat_button import RepeatButton
from ui.components.buttons.shuffle_button import ShuffleButton
from ui.components.buttons.like_track_button import LikeTrackButton
from ui.components.buttons.follow_user_button import FollowUserButton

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


class CurrentTrackControlBar(Widget):
    DEFAULT_CSS = """
        CurrentTrackControlBar {
            width: 100%;
            height: 3;
            margin-top: 1;
            margin-bottom: 1;
        }

        #CurrentTrackControlBarContainer {
            layout: horizontal;
            width: 100%;
            height: auto;
            align_vertical: middle;
        }

        #CurrentTrackControlBarContainer > * {
            width: auto;
            height: auto;
            padding: 0;
            margin: 0 1 0 0;
        }

        #CurrentTrackControlBarContainer > TrackProgressBarComponent {
            width: 1fr;
        }

        #volume {
            width: auto;
            height: auto;
        }

        #volume > VolumeSlider {
            width: auto;
            height: auto;
            padding: 1 0 0 0;
        }

        #track-something {
            width: 1fr;
            height: auto;

            & > #test {
                height: auto;

                & > TrackMetadata {
                    padding: 0 0 1 0;
                }
            }
        }

        #track-something > Image {
            width: 8;
            height: 3;
            margin: 0;
            padding: 0 1 0 0;
        }

        #shuffle-repeat {
            layout: horizontal;
        }

    """

    playlist: Reactive[Playlist] = reactive(Playlist(tracks=()))
    current_track: Reactive[Track | None] = reactive(None)

    is_playing: Reactive[bool] = reactive(False)
    is_shuffled: Reactive[bool] = reactive(False)
    is_repeated: Reactive[bool] = reactive(False)
    is_liked: Reactive[bool] = reactive(False)
    is_following: Reactive[bool] = reactive(False)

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
        with Horizontal(id="CurrentTrackControlBarContainer"):
            yield MusicPlayerButtonsComponent().data_bind(
                is_playing=self.__class__.is_playing,
            )

            with Horizontal(id="track-something"):
                yield Image()

                with Vertical(id="test"):
                    yield TrackMetadata().data_bind(
                        current_track=self.__class__.current_track,
                    )

                    yield TrackProgressBarComponent().data_bind(
                        current_track_playtime=self.__class__.current_track_playtime,
                        current_track_duration=self.__class__.current_track_duration,
                    )

            with Container(id="volume"):
                yield VolumeSlider()

            with Container(id="shuffle-repeat"):
                yield ShuffleButton().data_bind(
                    is_shuffled=self.__class__.is_shuffled,
                )

                yield RepeatButton().data_bind(
                    is_repeated=self.__class__.is_repeated,
                )

                yield LikeTrackButton().data_bind(
                    is_liked=self.__class__.is_liked,
                )

                yield FollowUserButton().data_bind(
                    is_following=self.__class__.is_following,
                )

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
