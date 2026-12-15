import pytest

from core.response import Response
from exceptions.soundcloud_errors import InvalidResponseError


def make_response(
    status: int = 200,
    body: bytes = b"{}",
    headers: dict[str, str] | None = None,
) -> Response:
    return Response(
        status=status,
        headers=headers if headers is not None else {},
        body=body,
    )


def test_json_returns_empty_dict_when_status_is_204() -> None:
    response: Response = Response(
        status=204,  # 204 HTTP status
        headers={},
        body=b'{"ignored": true}',
    )

    assert response.json() == {}


def test_json_returns_empty_dict_when_body_is_empty() -> None:
    response: Response = Response(
        status=200,
        headers={},
        body=b"",
    )

    assert response.json() == {}


def test_json_returns_parsed_json_object() -> None:
    response: Response = Response(
        status=200,
        headers={},
        body=b'{"id": 1, "name": "track"}',
    )

    assert response.json() == {"id": 1, "name": "track"}


def test_json_returns_dict_type() -> None:
    response: Response = Response(
        status=200,
        headers={},
        body=b'{"id": 1, "name": "track"}',
    )

    assert isinstance(response.json(), dict)


def test_json_raises_invalid_response_error_for_non_json_body() -> None:
    response: Response = Response(
        status=200,
        headers={},
        body=b"not json",
    )

    with pytest.raises(
        InvalidResponseError,
        match="SoundCloud returned a non-JSON response",
    ):
        response.json()


def test_json_raises_invalid_response_error_for_json_array() -> None:
    response: Response = Response(
        status=200,
        headers={},
        body=b"[1, 2]",
    )

    with pytest.raises(
        InvalidResponseError,
        match="Expected a JSON object, got list",
    ):
        response.json()


def test_json_raises_invalid_response_error_for_json_scalar() -> None:
    response: Response = Response(
        status=200,
        headers={},
        body=b"1",
    )

    with pytest.raises(
        InvalidResponseError,
        match="Expected a JSON object, got int",
    ):
        response.json()
