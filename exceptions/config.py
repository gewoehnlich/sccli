from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


class ConfigError(Exception): ...


class InvalidConfigFileFormatError(ConfigError):
    def __init__(self, datatype: str) -> None:
        self.message = f"Config expected to be dict, got {datatype}"


class ClientIdInvalidFormatError(ConfigError):
    def __init__(self, config_file: Path) -> None:
        self.message = f"Invalid soundcloud.client_id format in {config_file}"


class ConfigPathIsADirectoryError(ConfigError):
    def __init__(self, path: Path) -> None:
        self.message = f"Config path is a directory: {path}"


class ConfigFileMustBeUtf8EncodedError(ConfigError):
    def __init__(self, path: Path) -> None:
        self.message = f"Config file must be UTF-8 encoded: {path}"


class NoPermissionToReadConfigError(ConfigError):
    def __init__(self, path: Path) -> None:
        self.message = f"No permission to read config: {path}"


class ConfigFileNotFoundError(ConfigError):
    def __init__(self, path: Path) -> None:
        self.message = f"Config file not found: {path}"


class CannotReadConfigFileError(ConfigError):
    def __init__(self, path: Path) -> None:
        self.message = f"Cannot read config file: {path}"


class ClientSecretInvalidFormatError(ConfigError):
    def __init__(self, config_file: Path) -> None:
        self.message = (
            f"Invalid soundcloud.client_secret format in {config_file}"
        )


class ConfigFileIsEmptyError(ConfigError):
    def __init__(self, path: Path) -> None:
        self.message = f"Config file is empty: {path}"


class InvalidYamlConfigError(ConfigError):
    def __init__(self, path: Path) -> None:
        self.message = f"Invalid yaml config: {path}"
