from exceptions.config import ConfigError


class ServerConfigError(ConfigError):
    def __init__(self, message: str) -> None:
        self.message = message


class RedirectUriHasQueryError(ServerConfigError):
    def __init__(self, query: str) -> None:
        self.message = f"Redirect URI must not contain a query string: {query}"


class RedirectUriInvalidHostError(ServerConfigError):
    def __init__(self, host: str | None) -> None:
        self.message = (
            f"Redirect URI host must be localhost or 127.0.0.1, got: {host}"
        )


class RedirectUriNotHttpError(ServerConfigError):
    def __init__(self, scheme: str) -> None:
        self.message = f"Redirect URI must start with http://, got: {scheme}"


class RedirectUriNoPortError(ServerConfigError):
    def __init__(self, port: None) -> None:
        self.message = (
            f"Redirect URI must include a port, e.g. :16501, got: {port}"
        )


class RedirectUriHasFragmentError(ServerConfigError):
    def __init__(self, fragment: str) -> None:
        self.message = (
            f"Redirect URI must not contain a fragment string: {fragment}"
        )


class RedirectUriNoCallbackPathError(ServerConfigError):
    def __init__(self, path: str) -> None:
        self.message = f"Redirect URI must include a callback path, e.g. /callback, got: {path}"
