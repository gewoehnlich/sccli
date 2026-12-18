class ServerError(Exception): ...


class ServerIsAlreadyRunningError(ServerError):
    message = "Server is already running!"


class PortUnavailableError(ServerError):
    def __init__(self, port: int) -> None:
        self.message = f"Port unavailable error: {port}"


class CallbackTimeoutError(ServerError):
    message = "Callback timeout error!"


class ServerIsNotStartedError(ServerError):
    message = "Server is not started!"
