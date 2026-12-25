from dependency_injector.wiring import Provide, inject
from textual.app import ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.reactive import Reactive, reactive
from textual.widget import Widget

from core.di_container import DiContainer
from core.logger import Logger
from core.player import Player
from di.actions_container import ActionsContainer
from models.setting import Setting
from models.track import Track
from repositories.setting_repository import SettingRepository
from ui.components.buttons.follow_user_button import FollowUserButton
from ui.components.buttons.like_track_button import LikeTrackButton
from ui.components.buttons.repeat_button import RepeatButton
from ui.components.buttons.shuffle_button import ShuffleButton
from ui.components.buttons.next_track_button import NextTrackButton
from ui.components.buttons.pause_button import PauseButton
from ui.components.buttons.play_button import PlayButton
from ui.components.buttons.previous_track_button import PreviousTrackButton
from ui.events.current_track_changed import CurrentTrackChanged
from ui.events.track_current_playtime_changed import TrackCurrentPlaytimeChanged
from ui.widgets.components.music_player.image import Image
from ui.widgets.components.music_player.track_metadata import TrackMetadata
from ui.widgets.components.music_player.track_progress_bar import (
    TrackProgressBarComponent,
)
from ui.widgets.components.music_player.volume_slider import VolumeSlider
from values.playlist import Playlist


class MusicPlayerControlBar(Widget):
    DEFAULT_CSS = """
        MusicPlayerControlBar {
            width: 100%;
            height: 3;
            margin-bottom: 1;
        }

        #music-player-control-bar-container {
            layout: horizontal;
            width: 100%;
            height: auto;
            align_vertical: middle;

            & > * {
                width: auto;
                height: auto;
                padding: 0;
                margin: 0 2 0 0;
            }

            & > *:last-child {
                margin: 0 0 0 0;
            }
        }

        #playback-control-buttons {
            layout: horizontal;
            width: auto;
            height: auto;
        }

        #volume-container {
            width: auto;
            height: auto;

            & > VolumeSlider {
                width: auto;
                height: auto;
                padding: 1 0 0 0;
            }
        }

        #current-track-panel {
            width: 1fr;
            height: auto;

            & > #current-track-info {
                height: auto;

                & > TrackMetadata {
                    padding: 0 0 1 0;
                }
            }
        }

        #current-track-image {
            width: 8;
            height: 3;
            margin: 0;
            padding: 0 1 0 0;
        }
    """

    playlist: Reactive[Playlist] = reactive(Playlist(tracks=()))
    current_track: Reactive[Track | None] = reactive(None)

    is_playing: Reactive[bool] = reactive(False)
    is_shuffled: Reactive[bool] = reactive(False, init=False)
    is_repeated: Reactive[bool] = reactive(False, init=False)
    is_liked: Reactive[bool] = reactive(False)
    is_following: Reactive[bool] = reactive(False)

    current_track_playtime: Reactive[int] = reactive(0)
    current_track_duration: Reactive[int] = reactive(0)

    @inject
    def __init__(
        self,
        player: Player = Provide[DiContainer.player],
        actions: ActionsContainer = Provide[DiContainer.actions],
        settings_repository: SettingRepository = Provide[
            DiContainer.repositories().setting
        ],
        logger: Logger = Provide[DiContainer.logger],
    ) -> None:
        self.player: Player = player
        self.actions: ActionsContainer = actions
        self.settings_repository: SettingRepository = settings_repository
        self.logger: Logger = logger

        super().__init__()

    def compose(self) -> ComposeResult:
        with Horizontal(id="music-player-control-bar-container"):
            with Horizontal(id="playback-control-buttons"):
                yield PreviousTrackButton()
                yield PlayButton()
                yield PauseButton()
                yield NextTrackButton()

            with Horizontal(id="additional-control-buttons"):
                yield ShuffleButton().data_bind(
                    is_shuffled=self.__class__.is_shuffled,
                )
                yield RepeatButton().data_bind(
                    is_repeated=self.__class__.is_repeated,
                )

            with Horizontal(id="current-track-panel"):
                yield Image(id="current-track-image")

                with Vertical(id="current-track-info"):
                    yield TrackMetadata().data_bind(
                        current_track=self.__class__.current_track,
                    )
                    yield TrackProgressBarComponent().data_bind(
                        current_track_playtime=self.__class__.current_track_playtime,
                        current_track_duration=self.__class__.current_track_duration,
                    )

            with Container(id="volume-container"):
                yield VolumeSlider()

            with Horizontal(id="current-track-actions"):
                yield LikeTrackButton().data_bind(
                    is_liked=self.__class__.is_liked,
                )

                yield FollowUserButton().data_bind(
                    is_following=self.__class__.is_following,
                )

    async def on_mount(self) -> None:
        self.set_interval(1, self.update_current_track_info)

        self.register_player_events()

        stored_is_shuffled: Setting | None
        if (stored_is_shuffled := await self.settings_repository.get_one(
            primary_key="is_shuffled",
        )):
            self.is_shuffled = stored_is_shuffled.value == '1'

        stored_is_repeated: Setting | None
        if (stored_is_repeated := await self.settings_repository.get_one(
            primary_key="is_repeated",
        )):
            self.is_repeated = stored_is_repeated.value == '1'

    def watch_is_playing(self) -> None:
        if self.is_playing:
            self.query_one(PlayButton).display = "none"
            self.query_one(PauseButton).display = "block"
        else:
            self.query_one(PlayButton).display = "block"
            self.query_one(PauseButton).display = "none"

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
        image: Image = self.query_one(
            selector="#current-track-image",
            expect_type=Image,
        )

        if track is None:
            image.show_default()
            return

        self.is_liked = track.liked_at is not None
        # self.is_following = False # temp

        await image.load_artwork(track.artwork_url_large)

    async def watch_is_shuffled(self, is_shuffled: bool) -> None:
        await self.settings_repository.store(
            model=Setting(name="is_shuffled", value=is_shuffled)
        )

    async def watch_is_repeated(self, is_repeated: bool) -> None:
        await self.settings_repository.store(
            model=Setting(name="is_repeated", value=is_repeated)
        )

    async def on_shuffle_button_pressed(self) -> None:
        self.is_shuffled = not self.is_shuffled

    async def on_repeat_button_pressed(self) -> None:
        self.is_repeated = not self.is_repeated

    async def on_like_track_button_pressed(self) -> None:
        self.is_liked = not self.is_liked

    async def on_follow_user_button_pressed(self) -> None:
        self.is_following = not self.is_following
