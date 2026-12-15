import json
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, cast

from exceptions.soundcloud_errors import InvalidResponseError


@dataclass(frozen=True, slots=True)
class Response:
    status: int
    headers: Mapping[str, str]
    body: bytes

    def json(self) -> dict[str, Any]:
        if self.status == 204 or not self.body:
            return {}

        try:
            data: Any = json.loads(self.body)
        except ValueError as e:
            raise InvalidResponseError(
                "SoundCloud returned a non-JSON response"
            ) from e

        if not isinstance(data, dict):
            raise InvalidResponseError(
                f"Expected a JSON object, got {type(data).__name__}"
            )

        return cast("dict[str, Any]", data)
