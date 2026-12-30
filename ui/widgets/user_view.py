from dependency_injector.wiring import Provide, inject
from textual import events
from textual.app import ComposeResult
from textual.containers import Center, Container, Horizontal, Vertical
from textual.reactive import Reactive, reactive
from textual.widget import Widget
from textual.widgets import Static

from core.di_container import DiContainer
from core.logger import Logger
from core.player import Player
from di.actions_container import ActionsContainer
from models.track import Track
from models.user import User
from ui.components.buttons.follow_user_button import FollowUserButton
from ui.components.buttons.like_track_button import LikeTrackButton
from ui.components.buttons.pause_button import PauseButton
from ui.components.buttons.play_button import PlayButton
from ui.components.helpers.calculates_terminal_cell_dimensions import CalculatesTerminalCellDimensions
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
from ui.widgets.components.music_player.user_description import UserDescription
from ui.widgets.components.music_player.user_stats import UserStats
from ui.widgets.components.music_player.volume_slider import VolumeSlider
from values.playlist import Playlist


class UserView(Widget, CalculatesTerminalCellDimensions):
    user: Reactive[User | None] = reactive(None)
    username: Reactive[str] = reactive("")

    is_following: Reactive[bool] = reactive(False)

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
        with Vertical(id="user-view-container"):
            with Horizontal(id="header"):
                yield Image(id="user-image")
                yield TrackUsername(id="username").data_bind(
                    username=self.__class__.username,
                )
                yield FollowUserButton(id="follow-user-button").data_bind(
                    is_following=self.__class__.is_following,
                )

            with Horizontal(id="main"):
                with Vertical(id="left-side"):
                    ...

                with Vertical(id="right-side"):
                    yield UserStats(id="stats").data_bind(
                        user=self.__class__.user,
                    )
                    yield UserDescription(id="description").data_bind(
                        user=self.__class__.user,
                    )


    def on_resize(self, event: events.Resize) -> None:
        self.css()

    def on_mount(self) -> None:
        self.css()

    def css(self) -> None:
        cell_height, cell_width = self.terminal_cell_dimensions()

        # 250 x 250
        USER_IMAGE_SQUARE_SIDE: int = 250

        header: Horizontal = self.query_one(selector="#header", expect_type=Horizontal)
        header.styles.height = "auto"

        for child in header.children[:-1]:
            child.styles.padding = (0, 2, 0, 0)

        user_image_height: int = round(USER_IMAGE_SQUARE_SIDE / cell_height)
        user_image_width: int = round(USER_IMAGE_SQUARE_SIDE / cell_width)

        user_image = self.query_one(selector="#user-image", expect_type=Image)
        user_image.styles.height = user_image_height
        user_image.styles.width = user_image_width

        main: Horizontal = self.query_one(selector="#main", expect_type=Horizontal)
        main.styles.height = "1fr"

        left_side = self.query_one(selector="#left-side", expect_type=Vertical)
        left_side.styles.width = "1fr"

        right_side = self.query_one(selector="#right-side", expect_type=Vertical)
        right_side.styles.height = "1fr"
        right_side.styles.width = "25%"

        for child in right_side.children[:-1]:
            child.styles.padding = (0, 0, 1, 0)

        stats = right_side.query_one(selector=UserStats)
        stats.styles.height = "auto"

        stats_container = stats.query_one(
            selector="#user-stats-container",
            expect_type=Horizontal,
        )
        stats_container.styles.height = "auto"

        for stat in stats_container.children:
            stat.styles.height = "auto"

        description = self.query_one(selector="#description", expect_type=UserDescription)
        description.styles.height = "1fr"
        description.styles.width = "100%"
        description.styles.overflow_y = "auto"

    async def watch_user(self, user: User | None) -> None:
        image = self.query_one(selector="#user-image", expect_type=Image)

        if user is None:
            image.show_default()

            return

        self.username = user.username
        self.is_following = False # to-do

        await image.load_artwork(user.avatar_url)
