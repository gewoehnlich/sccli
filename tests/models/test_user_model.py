from __future__ import annotations

import pytest

from examples.responses.user import SOUNDCLOUD_API_USER_RESPONSE
from models.user import User
from tests.fixtures.db import *
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.types import PythonFormattedJson

IGNORED_SOUNDCLOUD_API_FIELDS: set[str] = {
    "kind",
    "created_at",
    "last_modified",
    "first_name",
    "last_name",
    "full_name",
    "city",
    "country",
    "public_favorites_count",
    "reposts_count",
    "plan",
    "myspace_name",
    "discogs_name",
    "website_title",
    "website",
    "comments_count",
    "online",
    "likes_count",
    "subscriptions",
    "station_urn",
}


@pytest.fixture
def soundcloud_api_user_response() -> PythonFormattedJson:
    return {
        key: value
        for key, value in SOUNDCLOUD_API_USER_RESPONSE.items()
        if key not in IGNORED_SOUNDCLOUD_API_FIELDS
    }


def test_no_field_is_both_stored_and_ignored() -> None:
    overlap = set(User.columns()) & IGNORED_SOUNDCLOUD_API_FIELDS

    assert not overlap, f"Fields both stored and ignored: {sorted(overlap)}"


def test_all_api_fields_are_handled() -> None:
    api_fields = set(SOUNDCLOUD_API_USER_RESPONSE)
    handled_fields = set(User.columns()) | IGNORED_SOUNDCLOUD_API_FIELDS

    unhandled = api_fields - handled_fields
    unknown = handled_fields - api_fields

    assert not unhandled, (
        f"API fields neither stored nor ignored: {sorted(unhandled)}"
    )
    assert not unknown, (
        f"Handled fields missing from the API response: {sorted(unknown)}"
    )


def test_all_expected_fields_from_api_are_stored(
    soundcloud_api_user_response: PythonFormattedJson,
) -> None:
    user: User = User.from_api(data=soundcloud_api_user_response)

    missing_columns = set(soundcloud_api_user_response) - set(user.columns())

    assert not missing_columns, (
        f"API fields not stored in User: {sorted(missing_columns)}"
    )

    for key, value in soundcloud_api_user_response.items():
        assert getattr(user, key) == value, f"{key} was not stored correctly"


def test_all_model_fields_are_present_in_api_response(
    soundcloud_api_user_response: PythonFormattedJson,
) -> None:
    missing_in_api = set(User.columns()) - set(soundcloud_api_user_response)

    assert not missing_in_api, (
        f"User fields missing from the API response: {sorted(missing_in_api)}"
    )
