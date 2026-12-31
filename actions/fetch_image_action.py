from __future__ import annotations

from dependency_injector.wiring import Provide, inject

from core.action import Action
from core.auth import Auth
from core.http_client import HttpClient
from core.request import Request
from models.image import Image
from repositories.image_repository import ImageRepository


class FetchImageAction(Action):
    @inject
    def __init__(
        self,
        auth: Auth = Provide["auth"],
        http_client: HttpClient = Provide["http_client"],
        image_repository: ImageRepository = Provide["repositories.image"],
    ) -> None:
        self.auth: Auth = auth
        self.http_client: HttpClient = http_client
        self.image_repository: ImageRepository = image_repository

    async def run(self, url: str) -> bytes:
        cached: Image | None = await self.image_repository.get_one(
            primary_key=url,
        )

        if cached is not None:
            return cached.data

        request: Request = Request(
            method=Request.METHODS.GET,
            url=url,
            access_token=await self.auth.get_access_token(),
            headers={"Content-Type": "image/jpeg"},
        )

        data: bytes = (await self.http_client.send(request=request)).body

        await self.image_repository.store(
            model=Image(url=url, data=data),
        )

        return data
