import pytest

from core.types import PythonFormattedJson
from examples.responses.user import SOUNDCLOUD_API_USER_RESPONSE
from models.user import User
from tests.fixtures.db import *


@pytest.fixture
def soundcloud_api_user_response() -> PythonFormattedJson:
    return {
        key: value
        for key, value in SOUNDCLOUD_API_USER_RESPONSE.items()
        if key not in User.IGNORED_SOUNDCLOUD_API_FIELDS
    }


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
    missing_in_api = (
        set(User.columns()) - set(soundcloud_api_user_response)
    )

    assert not missing_in_api, (
        f"User fields missing from the API response: {sorted(missing_in_api)}"
    )
