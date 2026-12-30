from __future__ import annotations

import asyncio
import socket

import pytest

from exceptions.server_errors import (
    CallbackTimeoutError,
    PortUnavailableError,
    ServerIsAlreadyRunningError,
    ServerIsNotStartedError,
)
from servers.http_server import HttpServer
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator

# The timeout HttpServer applies while reading a request. Tests that want to see
# that timeout fire quickly patch asyncio.timeout for exactly this value.
SERVER_REQUEST_TIMEOUT = 5

# How long the helpers below wait for the local server to answer.
FETCH_TIMEOUT = 2


def free_port() -> int:
    """Return a port that is free right now, so tests never fight over a fixed one."""
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


async def fetch(
    port: int,
    target: str = "/callback",
    method: str = "GET",
) -> tuple[int, dict[str, str], str]:
    """Send one raw HTTP request and return (status, lower-cased headers, body)."""
    async with asyncio.timeout(FETCH_TIMEOUT):
        reader, writer = await asyncio.open_connection("127.0.0.1", port)
        writer.write(
            f"{method} {target} HTTP/1.1\r\nHost: localhost\r\n\r\n".encode(),
        )
        await writer.drain()

        raw = (
            await reader.read()
        )  # the server closes the connection after answering
        writer.close()
        await writer.wait_closed()

    head, _, body = raw.partition(b"\r\n\r\n")
    status_line, *header_lines = head.decode().split("\r\n")
    status = int(status_line.split()[1])
    headers = {
        key.lower(): value
        for key, value in (line.split(": ", 1) for line in header_lines)
    }

    return status, headers, body.decode()


@pytest.fixture
async def server() -> AsyncGenerator[HttpServer]:
    http_server = HttpServer(
        host="127.0.0.1",
        port=free_port(),
        path="/callback",
    )
    await http_server.start()

    try:
        yield http_server
    finally:
        await http_server.stop()


async def test_wait_before_start_raises_error() -> None:
    http_server = HttpServer(
        host="127.0.0.1",
        port=free_port(),
        path="/callback",
    )

    with pytest.raises(ServerIsNotStartedError):
        await http_server.wait_for_callback(timeout=0.1)


async def test_start_twice_raises_error(server: HttpServer) -> None:
    with pytest.raises(ServerIsAlreadyRunningError):
        await server.start()


async def test_port_in_use_raises_error() -> None:
    with socket.socket() as blocker:
        blocker.bind(("127.0.0.1", 0))
        blocker.listen()
        port = blocker.getsockname()[1]

        http_server = HttpServer(host="127.0.0.1", port=port, path="/callback")

        with pytest.raises(PortUnavailableError):
            await http_server.start()


async def test_failed_start_leaves_a_live_future_behind() -> None:
    """Documents current behavior: start() creates the result future before binding,
    so a failed start leaves the server half started - wait_for_callback() waits
    for a callback that can never arrive instead of raising ServerIsNotStartedError.
    """
    with socket.socket() as blocker:
        blocker.bind(("127.0.0.1", 0))
        blocker.listen()
        port = blocker.getsockname()[1]

        http_server = HttpServer(host="127.0.0.1", port=port, path="/callback")

        with pytest.raises(PortUnavailableError):
            await http_server.start()

        with pytest.raises(CallbackTimeoutError):
            await http_server.wait_for_callback(timeout=0.1)


async def test_stop_is_idempotent_and_resets_state() -> None:
    http_server = HttpServer(
        host="127.0.0.1",
        port=free_port(),
        path="/callback",
    )
    await http_server.start()

    await http_server.stop()
    await http_server.stop()

    with pytest.raises(ServerIsNotStartedError):
        await http_server.wait_for_callback(timeout=0.1)


async def test_stop_does_not_resolve_a_pending_wait(server: HttpServer) -> None:
    """Documents current behavior: stop() drops the future without cancelling it,
    so a waiter keeps waiting until its own timeout expires.
    """
    waiter = asyncio.create_task(server.wait_for_callback(timeout=0.2))
    await asyncio.sleep(0)  # let the waiter start waiting

    await server.stop()

    with pytest.raises(CallbackTimeoutError):
        await waiter


async def test_can_restart_after_stop() -> None:
    http_server = HttpServer(
        host="127.0.0.1",
        port=free_port(),
        path="/callback",
    )

    await http_server.start()
    await http_server.stop()
    await http_server.start()

    try:
        status, _, _ = await fetch(http_server.port, "/callback?code=a&state=b")
        result = await http_server.wait_for_callback(timeout=1)
    finally:
        await http_server.stop()

    assert status == 200
    assert result.code == "a"


async def test_callback_returns_code_and_state(server: HttpServer) -> None:
    status, _, _ = await fetch(server.port, "/callback?code=abc&state=xyz")

    result = await server.wait_for_callback(timeout=1)

    assert status == 200
    assert result.code == "abc"
    assert result.state == "xyz"
    assert result.error is None


async def test_callback_arriving_while_waiting(server: HttpServer) -> None:
    waiter = asyncio.create_task(server.wait_for_callback(timeout=2))
    await asyncio.sleep(0)  # let the waiter start waiting

    await fetch(server.port, "/callback?code=abc&state=xyz")

    result = await waiter

    assert result.code == "abc"


async def test_two_waiters_receive_the_same_result(server: HttpServer) -> None:
    """There is a single future, so every waiter is handed the same callback."""
    first = asyncio.create_task(server.wait_for_callback(timeout=2))
    second = asyncio.create_task(server.wait_for_callback(timeout=2))
    await asyncio.sleep(0)  # let both waiters start waiting

    await fetch(server.port, "/callback?code=abc&state=xyz")

    assert (await first).code == "abc"
    assert (await second).code == "abc"


async def test_error_callback(server: HttpServer) -> None:
    await fetch(server.port, "/callback?error=access_denied&state=xyz")

    result = await server.wait_for_callback(timeout=1)

    assert result.error == "access_denied"
    assert result.code is None
    assert result.state == "xyz"


async def test_values_are_url_decoded(server: HttpServer) -> None:
    await fetch(server.port, "/callback?code=a%2Fb%20c&state=s")

    result = await server.wait_for_callback(timeout=1)

    assert result.code == "a/b c"


async def test_repeated_parameter_keeps_first_value(server: HttpServer) -> None:
    await fetch(server.port, "/callback?code=a&code=b&state=s")

    result = await server.wait_for_callback(timeout=1)

    assert result.code == "a"
    assert result.state == "s"


async def test_callback_without_parameters_finishes_with_empty_result(
    server: HttpServer,
) -> None:
    """Documents current behavior: any GET on the path completes the wait."""
    status, _, _ = await fetch(server.port, "/callback")

    result = await server.wait_for_callback(timeout=1)

    assert status == 200
    assert (result.code, result.state, result.error) == (None, None, None)


async def test_absolute_form_target_is_accepted(server: HttpServer) -> None:
    """Proxies send the full URL as the request target instead of just the path."""
    target = f"http://127.0.0.1:{server.port}/callback?code=abc&state=s"

    status, _, _ = await fetch(server.port, target)
    result = await server.wait_for_callback(timeout=1)

    assert status == 200
    assert result.code == "abc"


async def test_first_callback_wins(server: HttpServer) -> None:
    await fetch(server.port, "/callback?code=first&state=s")
    status, _, _ = await fetch(server.port, "/callback?code=second&state=s")

    result = await server.wait_for_callback(timeout=1)

    assert status == 200
    assert result.code == "first"


async def test_response_is_html_with_security_headers(
    server: HttpServer,
) -> None:
    status, headers, body = await fetch(server.port, "/callback?code=a&state=b")

    assert status == 200
    assert headers["content-type"].startswith("text/html")
    assert headers["cache-control"] == "no-store"
    assert headers["referrer-policy"] == "no-referrer"
    assert headers["connection"] == "close"
    assert int(headers["content-length"]) == len(body.encode())
    assert "Authentication finished" in body


async def test_wait_times_out_without_callback(server: HttpServer) -> None:
    with pytest.raises(CallbackTimeoutError):
        await server.wait_for_callback(timeout=0.05)


async def test_timeout_cancels_the_shared_future(server: HttpServer) -> None:
    """asyncio.wait_for cancels the future it awaits, so a wait that times out
    leaves the server holding a cancelled future that no later callback can fill.

    The server keeps answering requests, but wait_for_callback() can no longer
    deliver a result.
    """
    with pytest.raises(CallbackTimeoutError):
        await server.wait_for_callback(timeout=0.05)

    status, _, _ = await fetch(server.port, "/callback?code=late&state=s")
    assert status == 200  # the server is still alive and serving

    with pytest.raises(asyncio.CancelledError):
        await server.wait_for_callback(timeout=1)


@pytest.mark.parametrize(
    "target",
    ["/favicon.ico", "/", "/callback/extra", "/other?code=x"],
)
async def test_other_paths_get_404_and_do_not_finish_the_wait(
    server: HttpServer,
    target: str,
) -> None:
    status, _, _ = await fetch(server.port, target)

    assert status == 404

    with pytest.raises(CallbackTimeoutError):
        await server.wait_for_callback(timeout=0.05)


async def test_non_get_method_gets_404(server: HttpServer) -> None:
    status, _, _ = await fetch(
        server.port,
        "/callback?code=a&state=b",
        method="POST",
    )

    assert status == 404

    with pytest.raises(CallbackTimeoutError):
        await server.wait_for_callback(timeout=0.05)


async def test_stray_request_does_not_prevent_the_real_callback(
    server: HttpServer,
) -> None:
    await fetch(server.port, "/favicon.ico")
    await fetch(server.port, "/callback?code=abc&state=xyz")

    result = await server.wait_for_callback(timeout=1)

    assert result.code == "abc"


async def test_client_that_disconnects_immediately_does_not_break_the_server(
    server: HttpServer,
) -> None:
    """An empty request line must not take the handler - or the server - down."""
    _, writer = await asyncio.open_connection("127.0.0.1", server.port)
    writer.close()
    await writer.wait_closed()

    status, _, _ = await fetch(server.port, "/callback?code=abc&state=s")

    assert status == 200


async def test_oversized_request_line_is_dropped_and_server_survives(
    server: HttpServer,
) -> None:
    """A request line longer than asyncio's 64 KiB stream limit is rejected
    without a response, and the server keeps serving afterwards.
    """
    try:
        reader, writer = await asyncio.open_connection("127.0.0.1", server.port)
        writer.write(b"GET /" + b"a" * 100_000 + b" HTTP/1.1\r\n\r\n")
        await writer.drain()
        async with asyncio.timeout(FETCH_TIMEOUT):
            data = await reader.read()
        writer.close()
        await writer.wait_closed()
    except ConnectionError:
        data = b""  # the server may reset the connection instead

    assert data == b""  # no HTTP response was sent

    status, _, _ = await fetch(server.port, "/callback?code=abc&state=s")

    assert status == 200


async def test_stalled_connection_does_not_block_others_and_is_dropped(
    server: HttpServer,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    real_timeout = asyncio.timeout

    def fast_timeout(delay: float, *args, **kwargs):
        # Shorten only the server's own request timeout, leave the helpers alone.
        if delay == SERVER_REQUEST_TIMEOUT:
            return real_timeout(0.1, *args, **kwargs)
        return real_timeout(delay, *args, **kwargs)

    monkeypatch.setattr(asyncio, "timeout", fast_timeout)

    reader, writer = await asyncio.open_connection("127.0.0.1", server.port)
    writer.write(
        b"GET /callback HTTP/1.1\r\n",
    )  # the headers are never finished
    await writer.drain()

    status, _, _ = await fetch(server.port, "/callback?code=abc&state=s")
    result = await server.wait_for_callback(timeout=1)

    assert status == 200
    assert result.code == "abc"

    async with asyncio.timeout(FETCH_TIMEOUT):
        assert await reader.read() == b""  # the stalled connection was closed
    writer.close()
    await writer.wait_closed()
