from typing import Any

import pytest

from core.request import Request
from exceptions.soundcloud_errors import BuildUrlError


def test_default_headers_are_set() -> None:
    headers: dict[str, Any] = Request(
        method=Request.METHODS.GET,
        url=Request.URLS.API,
        # no headers and access_token are passed
    ).headers

    assert headers["Accept"] == "application/json; charset=utf-8"
    assert headers["Content-Type"] == "application/x-www-form-urlencoded"
    assert "Authorization" not in headers


def test_custom_headers_are_not_overridden() -> None:
    headers: dict[str, Any] = Request(
        method=Request.METHODS.GET,
        url=Request.URLS.API,
        headers={
            "Accept": "text/plain",
            "Content-Type": "application/json",
        },
    ).headers

    assert headers["Accept"] == "text/plain"
    assert headers["Content-Type"] == "application/json"


def test_access_token_sets_authorization_header() -> None:
    headers: dict[str, Any] = Request(
        method=Request.METHODS.GET,
        url=Request.URLS.API,
        access_token="abc123",
    ).headers

    assert headers["Authorization"] == "OAuth abc123"


def test_access_token_overrides_custom_authorization_header() -> None:
    headers: dict[str, Any] = Request(
        method=Request.METHODS.GET,
        url=Request.URLS.API,
        headers={"Authorization": "Bearer old"},
        access_token="abc123",
    ).headers

    assert headers["Authorization"] == "OAuth abc123"


def test_params_and_data_are_stored() -> None:
    post_request: Request = Request(
        method=Request.METHODS.POST,
        url=Request.URLS.API,
        data={"grant_type": "refresh_token"},
    )

    assert post_request.params == {}
    assert post_request.data == {"grant_type": "refresh_token"}

    get_request: Request = Request(
        method=Request.METHODS.GET,
        url=Request.URLS.API,
        data={"q": "lofi"},
    )

    assert get_request.params == {"q": "lofi"}
    assert get_request.data == {}


def test_get_uses_params_not_data() -> None:
    request: Request = Request(
        method=Request.METHODS.GET,
        url=Request.URLS.API,
        data={"name": "track"},
    )

    assert request.params == {"name": "track"}
    assert request.data == {}


def test_post_uses_data_not_params() -> None:
    request: Request = Request(
        method=Request.METHODS.POST,
        url=Request.URLS.API,
        data={"name": "track"},
    )

    assert request.params == {}
    assert request.data == {"name": "track"}


def test_put_uses_data_not_params() -> None:
    request: Request = Request(
        method=Request.METHODS.PUT,
        url=Request.URLS.API,
        data={"name": "track"},
    )

    assert request.params == {}
    assert request.data == {"name": "track"}


def test_delete_uses_params_not_data() -> None:
    request: Request = Request(
        method=Request.METHODS.DELETE,
        url=Request.URLS.API,
        data={"name": "track"},
    )

    assert request.params == {"name": "track"}
    assert request.data == {}


def test_params_and_data_default_to_empty() -> None:
    request: Request = Request(
        method=Request.METHODS.GET,
        url=Request.URLS.API,
    )

    assert request.params == {}
    assert request.data == {}


def test_get_data_values_are_stringified_and_none_omitted() -> None:
    request: Request = Request(
        method=Request.METHODS.GET,
        url=Request.URLS.API,
        data={
            "a": True,
            "b": False,
            "c": 123,
            "d": None,
            "e": "True",
        },
    )

    assert request.params == {
        "a": "true",
        "b": "false",
        "c": "123",
        "e": "True",
    }


def test_post_data_values_are_stringified_and_none_omitted() -> None:
    request: Request = Request(
        method=Request.METHODS.POST,
        url=Request.URLS.TOKEN,
        data={
            "grant_type": "refresh_token",
            "a": True,
            "b": None,
        },
    )

    assert request.data == {
        "grant_type": "refresh_token",
        "a": "true",
    }


def test_put_data_values_are_stringified_and_none_omitted() -> None:
    request: Request = Request(
        method=Request.METHODS.PUT,
        url=Request.URLS.TOKEN,
        data={
            "grant_type": "refresh_token",
            "a": True,
            "b": None,
        },
    )

    assert request.data == {
        "grant_type": "refresh_token",
        "a": "true",
    }


def test_delete_data_values_are_stringified_and_none_omitted() -> None:
    request: Request = Request(
        method=Request.METHODS.DELETE,
        url=Request.URLS.API,
        data={
            "id": 1,
            "a": True,
            "b": None,
        },
    )

    assert request.params == {
        "id": "1",
        "a": "true",
    }


def test_build_url_returns_base_url_for_get_without_params() -> None:
    request: Request = Request(
        method=Request.METHODS.GET,
        url=Request.URLS.API,
    )

    assert request.build_url() == Request.URLS.API


def test_build_url_returns_base_url_for_delete_without_params() -> None:
    request: Request = Request(
        method=Request.METHODS.DELETE,
        url=Request.URLS.API,
    )

    assert request.build_url() == Request.URLS.API


def test_build_url_returns_base_url_for_post_and_put() -> None:
    post_request: Request = Request(
        method=Request.METHODS.POST,
        url=Request.URLS.TOKEN,
        data={"grant_type": "authorization_code"},
    )

    put_request: Request = Request(
        method=Request.METHODS.PUT,
        url=Request.URLS.API,
        data={"name": "track"},
    )

    assert post_request.build_url() == Request.URLS.TOKEN
    assert put_request.build_url() == Request.URLS.API


def test_build_url_appends_query_params_for_get() -> None:
    request: Request = Request(
        method=Request.METHODS.GET,
        url=Request.URLS.API,
        data={"q": "lofi", "limit": 10},
    )

    assert request.build_url() == "https://api.soundcloud.com/?q=lofi&limit=10"


def test_build_url_appends_query_params_for_delete() -> None:
    request: Request = Request(
        method=Request.METHODS.DELETE,
        url=Request.URLS.API,
        data={"id": 1},
    )

    assert request.build_url() == "https://api.soundcloud.com/?id=1"


def test_build_url_replaces_existing_query_params() -> None:
    request: Request = Request(
        method=Request.METHODS.GET,
        url="https://api.soundcloud.com/tracks?foo=bar",
        data={"foo": "baz"},
    )

    assert request.build_url() == "https://api.soundcloud.com/tracks?foo=baz"


def test_build_url_preserves_unrelated_existing_query_params() -> None:
    request: Request = Request(
        method=Request.METHODS.GET,
        url="https://api.soundcloud.com/tracks?foo=bar",
        data={"q": "lofi"},
    )

    assert (
        request.build_url()
        == "https://api.soundcloud.com/tracks?foo=bar&q=lofi"
    )


def test_build_url_raises_build_url_error_for_invalid_url() -> None:
    request: Request = Request(
        method=Request.METHODS.GET,
        url="http://example.com:abc",
    )

    with pytest.raises(BuildUrlError):
        request.build_url()
