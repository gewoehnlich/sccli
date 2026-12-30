import asyncio
from http import HTTPStatus
from urllib.parse import parse_qs, urlsplit

from core.server import Server
from exceptions.server_errors import (
    CallbackTimeoutError,
    PortUnavailableError,
    ServerIsAlreadyRunningError,
    ServerIsNotStartedError,
)
from values.callback_result import CallbackResult


class HttpServer(Server):
    def __init__(self, host: str, port: int, path: str) -> None:
        super().__init__(host=host, port=port, path=path)

        self._server: asyncio.Server | None = None
        self._result: asyncio.Future[CallbackResult] | None = None

    async def start(self) -> None:
        if self._server is not None:
            raise ServerIsAlreadyRunningError

        self._result = asyncio.get_running_loop().create_future()

        try:
            self._server = await asyncio.start_server(
                self._handle_callback,
                self.host,
                self.port,
            )
        except OSError as e:
            raise PortUnavailableError(port=self.port) from e

    async def wait_for_callback(self, timeout: float) -> CallbackResult:
        if self._result is None:
            raise ServerIsNotStartedError

        try:
            return await asyncio.wait_for(self._result, timeout)
        except TimeoutError as e:
            raise CallbackTimeoutError from e

    async def stop(self) -> None:
        if self._server is not None:
            self._server.close()
            await self._server.wait_closed()

        self._server = None
        self._result = None

    async def _handle_callback(
        self,
        reader: asyncio.StreamReader,
        writer: asyncio.StreamWriter,
    ) -> None:
        try:
            async with asyncio.timeout(5):
                request_line = (await reader.readline()).decode("latin-1")
                while (await reader.readline()).strip():
                    pass

            method, _, rest = request_line.partition(" ")
            url = urlsplit(rest.split(" ")[0])

            status, message = HTTPStatus.NOT_FOUND, "Not found"

            if method == "GET" and url.path == self.path:
                params = {k: v[0] for k, v in parse_qs(url.query).items()}

                if self._result is not None and not self._result.done():
                    self._result.set_result(
                        CallbackResult(
                            code=params.get("code"),
                            state=params.get("state"),
                            error=params.get("error"),
                        ),
                    )

                status, message = (
                    HTTPStatus.OK,
                    "Authentication finished. You can close this tab.",
                )

            body = f"<!doctype html><meta charset='utf-8'><p>{message}</p>".encode()
            head = (
                f"HTTP/1.1 {status.value} {status.phrase}\r\n"
                "Content-Type: text/html; charset=utf-8\r\n"
                f"Content-Length: {len(body)}\r\n"
                "Cache-Control: no-store\r\n"
                "Referrer-Policy: no-referrer\r\n"
                "Connection: close\r\n\r\n"
            )

            writer.write(head.encode() + body)
            await writer.drain()
        except TimeoutError, ConnectionError, ValueError:
            pass
        finally:
            writer.close()
