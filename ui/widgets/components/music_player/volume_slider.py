from __future__ import annotations

from dependency_injector.wiring import Provide, inject
from textual.containers import Horizontal
from textual.reactive import Reactive, reactive
from textual.widget import Widget
from textual.widgets import Static

from core.di import Di
from models.setting import Setting
from ui.components.progress_bars.volume_progress_bar import VolumeProgressBar
from ui.components.statics.volume_static import VolumeStatic
from typing import TYPE_CHECKING
from repositories.setting_repository import SettingRepository
from core.player import Player

if TYPE_CHECKING:
    from ui.events.volume_changed import VolumeChanged
    from textual.app import ComposeResult


class VolumeSlider(Widget):
    DEFAULT_CSS = """
        VolumeSlider {
            layout: vertical;

            min-width: 21;
            width: 21;
            max-width: 21;

            height: 2;
        }

        #volume-slider-static-container {
            width: auto;
            height: auto;
        }

        #volume-slider-label {
            width: auto;
            padding: 0 1 0 0;
        }

        #volume-slider-value {
            padding: 0;
            width: auto;
        }

        #volume-slider-percent {
            width: auto;
        }

        VolumeProgressBar {
            width: 21;
        }
    """

    volume: Reactive[int | None] = reactive(None)

    @inject
    def __init__(
        self,
        player: Player = Provide[Di.player],
        setting_repository: SettingRepository = Provide[
            Di.repositories().setting
        ],
    ) -> None:
        self.player: Player = player
        self.setting_repository: SettingRepository = setting_repository

        super().__init__(id="volume-slider")

    def compose(self) -> ComposeResult:
        with Horizontal(
            id="volume-slider-static-container",
        ):
            yield Static(
                id="volume-slider-label",
                content="VOLUME:",
            )

            yield VolumeStatic(id="volume-slider-value").data_bind(
                volume=VolumeSlider.volume,
            )

            yield Static(
                id="volume-slider-percent",
                content="%",
            )

        yield VolumeProgressBar(
            max_volume=self.player.MAX_VOLUME,
        ).data_bind(
            volume=VolumeSlider.volume,
        )

    async def on_mount(self) -> None:
        volume_setting = await self.setting_repository.get_one(
            primary_key="volume",
        )

        if volume_setting:
            self.volume = int(volume_setting.value)

    async def watch_volume(self, volume: int | None) -> None:
        if volume:
            await self.setting_repository.store(
                model=Setting(
                    name="volume",
                    value=str(volume),
                ),
            )

        self.player.update_volume(volume or 0)

    def on_volume_changed(self, event: VolumeChanged) -> None:
        self.volume = event.volume
