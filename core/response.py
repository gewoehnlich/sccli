from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, cast, TYPE_CHECKING

from exceptions.soundcloud_errors import InvalidResponseError

if TYPE_CHECKING:
    from collections.abc import Mapping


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
            msg = "SoundCloud returned a non-JSON response"
            raise InvalidResponseError(
                msg,
            ) from e

        if not isinstance(data, dict):
            msg = f"Expected a JSON object, got {type(data).__name__}"
            raise InvalidResponseError(
                msg,
            )

        return cast("dict[str, Any]", data)
