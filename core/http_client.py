from __future__ import annotations

import aiohttp
from dependency_injector.wiring import Provide, inject

from core.logger import Logger
from core.response import Response
from exceptions.soundcloud_errors import *
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.request import Request


class HttpClient:
    TIMEOUT = aiohttp.ClientTimeout(total=10)

    @inject
    def __init__(
        self,
        logger: Logger = Provide["logger"],
        proxy_endpoint: str | None = None,
    ) -> None:
        self._proxy: str | None = proxy_endpoint
        self._session: aiohttp.ClientSession | None = None
        self._logger: Logger = logger

    async def send(self, request: Request) -> Response:
        try:
            if self._session is None or self._session.closed:
                self._session = aiohttp.ClientSession(timeout=self.TIMEOUT)

            async with self._session.request(
                method=request.method.value,
                url=request.build_url(),
                headers=request.headers,
                data=request.data or None,
                proxy=self._proxy,
            ) as response:
                raw = Response(
                    status=response.status,
                    headers=response.headers,
                    body=await response.read(),
                )
        except (aiohttp.ClientError, TimeoutError) as e:
            msg = f"Could not reach SoundCloud: {type(e).__name__}"
            raise SoundcloudConnectionError(
                msg,
            ) from e

        if raw.status < 400:
            return raw

        self._logger.error(
            message=(
                "HttpClient error: \n"
                f"   status - {raw.status!s},\n"
                f"   headers - {raw.headers!s},\n"
                f"   body - {raw.body!s}"
            ),
        )

        try:
            body = raw.json()
        except InvalidResponseError:
            body = {}

        message: str = str(body.get("error"))

        status: int = raw.status

        oauth_errors: dict[str, type[ApiError]] = {
            "invalid_grant": InvalidGrantError,
            "unsupported_grant": UnsupportedGrantError,
            "unsupported_grant_type": UnsupportedGrantError,
            "invalid_client": InvalidClientError,
            "invalid_scope": InvalidScopeError,
            "unauthorized_client": UnauthorizedClientError,
        }

        if status in (400, 401) and message in oauth_errors:
            raise oauth_errors[message](status, message)

        if status == 429:
            spam_warning_urn = body.get("spam_warning_urn")

            raise TooManyRequestsError(
                status=status,
                message=message,
                spam_warning_urn=spam_warning_urn,
            )

        status_errors: dict[int, type[ApiError]] = {
            400: BadRequestError,
            401: UnauthorizedError,
            403: ForbiddenError,
            404: NotFoundError,
            406: NotAcceptableError,
            422: UnprocessableEntityError,
            504: GatewayTimeoutError,
        }

        error_class = status_errors.get(status) or (
            ServerError if status >= 500 else ApiError
        )

        raise error_class(status, message)

    async def close(self) -> None:
        if self._session is not None and not self._session.closed:
            await self._session.close()
