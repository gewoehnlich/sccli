from __future__ import annotations

from io import BytesIO
from typing import Any, TYPE_CHECKING

from dependency_injector.wiring import Provide, inject
from PIL import Image as PILImage
from textual.reactive import Reactive, reactive
from textual.widget import Widget
from textual_image.widget import Image as BaseImage

from core.di import Di
from actions.fetch_image_action import FetchImageAction

if TYPE_CHECKING:
    from textual.app import ComposeResult
    from PIL.ImageFile import ImageFile


class Image(Widget):
    DEFAULT_CSS = """
        Image {
            width: 100%;
            height: 100%;
        }
    """

    DEFAULT_IMAGE: str = "dist/image.jpg"

    image: Reactive[ImageFile | None] = reactive(None)

    @inject
    def __init__(
        self,
        fetch_image_action: FetchImageAction = Provide[
            Di.actions().fetch_image
        ],
        **kwargs: Any,
    ) -> None:
        self.fetch_image_action: FetchImageAction = fetch_image_action

        super().__init__(**kwargs)

    def compose(self) -> ComposeResult:
        pil_image: ImageFile = PILImage.open(self.DEFAULT_IMAGE)

        yield BaseImage(pil_image)

    def watch_image(self, image: ImageFile | None) -> None:
        if image is not None:
            self.query_one(BaseImage).image = image

    def show_default(self) -> None:
        self.image = PILImage.open(self.DEFAULT_IMAGE)

    async def load_artwork(self, url: str | None) -> None:
        image: ImageFile | None = None

        if url:
            data = await self.fetch_image_action.run(url=url)

            image = PILImage.open(BytesIO(data))
            image.load()

        if image is None:
            self.show_default()
        else:
            self.image = image
