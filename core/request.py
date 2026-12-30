from typing import Any

from yarl import URL

from domain.enums.http_method_enum import HttpMethodEnum
from exceptions.soundcloud_errors import BuildUrlError


class Request:
    class METHODS:
        GET: HttpMethodEnum = HttpMethodEnum.GET
        POST: HttpMethodEnum = HttpMethodEnum.POST
        PUT: HttpMethodEnum = HttpMethodEnum.PUT
        DELETE: HttpMethodEnum = HttpMethodEnum.DELETE

    class URLS:
        AUTHORIZATION: str = "https://secure.soundcloud.com/authorize"
        TOKEN: str = "https://secure.soundcloud.com/oauth/token"
        REFRESH_TOKEN: str = "https://secure.soundcloud.com/oauth/token"
        API: str = "https://api.soundcloud.com"

    def __init__(
        self,
        method: HttpMethodEnum,
        url: str,
        headers: dict[str, str] | None = None,
        data: dict[str, Any] | None = None,
        access_token: str | None = None,
    ) -> None:
        self.method: HttpMethodEnum = method
        self.url: str = url

        self.params: dict[str, str] = {}
        self.data: dict[str, str] = {}

        values: dict[str, str] = {
            key: str(value).lower() if isinstance(value, bool) else str(value)
            for key, value in (data or {}).items()
            if value is not None
        }

        if method in (self.METHODS.GET, self.METHODS.DELETE):
            self.params = values
        else:
            self.data = values

        self.headers: dict[str, str] = dict(headers or {})
        self.headers.setdefault("Accept", "application/json; charset=utf-8")
        self.headers.setdefault(
            "Content-Type",
            "application/x-www-form-urlencoded",
        )

        if access_token:
            self.headers["Authorization"] = f"OAuth {access_token}"

    def build_url(self) -> str:
        if self.method in (self.METHODS.GET, self.METHODS.DELETE):
            try:
                return str(URL(self.url).update_query(self.params))
            except (TypeError, ValueError) as e:
                msg = "Could not build the URL"
                raise BuildUrlError(msg) from e

        return self.url
