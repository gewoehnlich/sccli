from core.http_client import HttpClient
from core.request import Request
from core.response import Response
from exceptions.soundcloud_errors import ApiError


class SignOut:
    def __init__(self, http_client: HttpClient) -> None:
        self._http_client: HttpClient = http_client

    async def run(self, access_token: str) -> bool:
        response: Response = await self._http_client.send(
            request=Request(
                method=Request.METHODS.POST,
                url=f"{Request.URLS.API}/sign-out",
                access_token=access_token,
            ),
        )

        if response.status != 200:
            raise ApiError(
                response.status,
                "Sign out did not return a success response",
            )

        return True
