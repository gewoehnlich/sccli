from typing import Any

from yarl import URL

from domain.enums.http_method_enum import HttpMethodEnum
from exceptions.soundcloud_errors import (
    BuildUrlError,
    UnsupportedApiEndpointException,
)


class Request:
    class METHOD:
        GET: HttpMethodEnum = HttpMethodEnum.GET
        POST: HttpMethodEnum = HttpMethodEnum.POST
        PUT: HttpMethodEnum = HttpMethodEnum.PUT
        DELETE: HttpMethodEnum = HttpMethodEnum.DELETE

    class URL:
        AUTHORIZATION = "https://secure.soundcloud.com/authorize"
        TOKEN = "https://secure.soundcloud.com/oauth/token"
        REFRESH_TOKEN = "https://secure.soundcloud.com/oauth/token"
        API = "https://api.soundcloud.com"
        SNDCDN = "https://i1.sndcdn.com"

    def __init__(
        self,
        method: HttpMethodEnum,
        url: str,
        headers: dict[str, str] | None = None,
        data: dict[str, Any] | None = None,
        access_token: str | None = None,
    ) -> None:
        if not any(
            url.startswith(api_endpoint)
            for api_endpoint in (
                self.URL.AUTHORIZATION,
                self.URL.TOKEN,
                self.URL.REFRESH_TOKEN,
                self.URL.API,
                self.URL.SNDCDN,
            )
        ):
            raise UnsupportedApiEndpointException(
                f"Unsupported API endpoint: {url}"
            )

        self.method: HttpMethodEnum = method
        self.url: str = url

        values = {
            key: str(value).lower() if isinstance(value, bool) else str(value)
            for key, value in (data or {}).items()
            if value is not None
        }

        if method in (self.METHOD.GET, self.METHOD.DELETE):
            self.params: dict[str, str] = values
            self.data: dict[str, str] = {}
        else:
            self.params = {}
            self.data = values

        self.headers: dict[str, str] = dict(headers or {})
        self.headers.setdefault("Accept", "application/json; charset=utf-8")
        self.headers.setdefault("Content-Type", "application/x-www-form-urlencoded")

        if access_token:
            self.headers["Authorization"] = f"OAuth {access_token}"

    def build_url(self) -> str:
        if self.method in (self.METHOD.GET, self.METHOD.DELETE):
            try:
                return str(URL(self.url).update_query(self.params))
            except (TypeError, ValueError) as e:
                raise BuildUrlError("Could not build the URL") from e

        return self.url
