class AuthError(Exception): ...


class AuthorizationDeniedError(AuthError):
    def __init__(self, message: str) -> None:
        self.message = f"Authorization denied error: {message}"


class StateMismatchError(AuthError):
    message = "State mismatch error!"
