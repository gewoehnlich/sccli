from __future__ import annotations

import pytest

from examples.responses.track import SOUNDCLOUD_API_TRACK_RESPONSE
from models.track import Track
from tests.fixtures.db import *
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.types import PythonFormattedJson

IGNORED_SOUNDCLOUD_API_FIELDS: set[str] = {
    "kind",
    "embeddable_by",
    "purchase_url",
    "purchase_title",
    "label_name",
    "release",
    "isrc",
    "release_year",
    "release_month",
    "release_day",
    "license",
    "user",
    "download_url",
    "available_country_codes",
    "download_count",
    "downloadable",
    "policy",
}

ADDED_CUSTOM_FIELDS: set[str] = {
    "user_id",
    "streams",
}


@pytest.fixture
def soundcloud_api_track_response() -> PythonFormattedJson:
    return {
        key: value
        for key, value in SOUNDCLOUD_API_TRACK_RESPONSE.items()
        if key not in IGNORED_SOUNDCLOUD_API_FIELDS
    }


def test_no_field_is_both_stored_and_ignored() -> None:
    overlap = set(Track.columns()) & IGNORED_SOUNDCLOUD_API_FIELDS

    assert not overlap, f"Fields both stored and ignored: {sorted(overlap)}"


def test_all_api_fields_are_handled() -> None:
    api_fields = set(SOUNDCLOUD_API_TRACK_RESPONSE)
    handled_fields = set(Track.columns()) | IGNORED_SOUNDCLOUD_API_FIELDS

    unhandled = api_fields - handled_fields
    unknown = handled_fields - api_fields - ADDED_CUSTOM_FIELDS

    assert not unhandled, (
        f"API fields neither stored nor ignored: {sorted(unhandled)}"
    )
    assert not unknown, (
        f"Handled fields missing from the API response: {sorted(unknown)}"
    )


def test_all_expected_fields_from_api_are_stored(
    soundcloud_api_track_response: PythonFormattedJson,
) -> None:
    track: Track = Track.from_api(data=soundcloud_api_track_response, user_id=1)

    missing_columns = set(soundcloud_api_track_response) - set(track.columns())

    assert not missing_columns, (
        f"API fields not stored in Track: {sorted(missing_columns)}"
    )

    for key, value in soundcloud_api_track_response.items():
        assert getattr(track, key) == value, f"{key} was not stored correctly"


def test_all_model_fields_are_present_in_api_response(
    soundcloud_api_track_response: PythonFormattedJson,
) -> None:
    missing_in_api = (
        set(Track.columns())
        - set(soundcloud_api_track_response)
        - ADDED_CUSTOM_FIELDS
    )

    assert not missing_in_api, (
        f"Track fields missing from the API response: {sorted(missing_in_api)}"
    )
