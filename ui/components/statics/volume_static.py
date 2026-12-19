from textual.reactive import Reactive, reactive
from textual.widgets import Static


class VolumeStatic(Static):
    DEFAULT_CSS = """
        VolumeStatic {
            width: auto;
            height: auto;
        }
    """

    volume: Reactive[int | None] = reactive(None)

    def watch_volume(self, volume: int) -> None:
        self.update(content=str(volume or 0))
