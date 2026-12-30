from __future__ import annotations

from typing import Any, cast, TYPE_CHECKING

import yaml

from core.config import Config
from exceptions.config import (
    CannotReadConfigFileError,
    ConfigFileIsEmptyError,
    ConfigFileMustBeUtf8EncodedError,
    ConfigFileNotFoundError,
    ConfigPathIsADirectoryError,
    InvalidConfigFileFormatError,
    InvalidYamlConfigError,
    NoPermissionToReadConfigError,
)

if TYPE_CHECKING:
    from core.types import ConfigFileData
    from pathlib import Path


class ConfigLoader:
    @staticmethod
    def load(path: Path) -> Config:
        try:
            with path.open(mode="r", encoding="utf-8") as f:
                data: Any = yaml.safe_load(f)
        except FileNotFoundError as e:
            raise ConfigFileNotFoundError(path=path) from e
        except IsADirectoryError as e:
            raise ConfigPathIsADirectoryError(path=path) from e
        except PermissionError as e:
            raise NoPermissionToReadConfigError(path=path) from e
        except OSError as e:
            raise CannotReadConfigFileError(path=path) from e
        except UnicodeDecodeError as e:
            raise ConfigFileMustBeUtf8EncodedError(path=path) from e
        except yaml.YAMLError as e:
            raise InvalidYamlConfigError(path=path) from e

        if data is None:
            raise ConfigFileIsEmptyError(path=path)

        if not isinstance(data, dict):
            raise InvalidConfigFileFormatError(datatype=type(data).__name__)

        config_file_data: ConfigFileData = cast("ConfigFileData", data)

        return Config.from_config_file_data(
            config_file_data=config_file_data,
            path=path,
        )
