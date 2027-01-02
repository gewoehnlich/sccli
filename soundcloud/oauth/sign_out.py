from __future__ import annotations

from dependency_injector.wiring import Provide, inject

from soundcloud.soundcloud_api_endpoint import SoundcloudApiEndpoint
from core.auth import Auth
from core.logger import Logger
from core.request import Request
from exceptions.soundcloud_errors import ApiError
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.response import Response
    from core.http_client import HttpClient


class SignOut(SoundcloudApiEndpoint):
    PATH: str = "/sign-out"

    @inject
    def __init__(
        self,
        auth: Auth = Provide["auth"],
        http_client: HttpClient = Provide["http_client"],
        logger: Logger = Provide["logger"],
    ) -> None:
        self._auth: Auth = auth
        self._http_client: HttpClient = http_client
        self._logger: Logger = logger

    async def run(self) -> bool:
        response: Response = await self._http_client.send(
            request=Request(
                method=Request.METHODS.POST,
                url=f"{Request.URLS.API}{self.PATH}",
                access_token=await self._auth.get_access_token(),
            ),
        )

        if response.status != 200:
            raise ApiError(
                response.status,
                "Sign out did not return a success response",
            )

        return True
