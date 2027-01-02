from typing import Any


class SoundcloudApiEndpoint:
    PATH: str

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)

        if not cls.PATH:
            raise TypeError(
                f"{cls.__name__} must define PATH"
            )
