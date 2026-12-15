# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import pytest

from garlicsmtp.network.text.connection import TextConnection


class FakeSocket:
    def __init__(
        self,
        incoming: bytes | None = None,
    ):
        if incoming is None:
            incoming = (
                b"220 smtp.example.com\r\n"
            )

        self.incoming = incoming
        self.sent = b""
        self.closed = False

    def recv(
        self,
        size: int,
    ) -> bytes:
        if not self.incoming:
            return b""

        chunk = self.incoming[:size]

        self.incoming = self.incoming[
            size:
        ]

        return chunk

    def sendall(
        self,
        data: bytes,
    ) -> None:
        self.sent += data

    def close(
        self,
    ) -> None:
        self.closed = True


def test_connection_send_receive():

    conn = TextConnection()

    conn.socket = FakeSocket()

    conn.send("EHLO test\r\n")

    assert conn.socket.sent == b"EHLO test\r\n"

    assert conn.receive() == "220 smtp.example.com\r\n"


def test_text_connection_sends_bytes():

    connection = TextConnection()

    connection.socket = FakeSocket()

    connection.send_bytes(
        b"binary-data"
    )

    assert connection.socket.sent == b"binary-data"


def test_text_connection_receives_exact_bytes():
    connection = TextConnection()

    connection.socket = FakeSocket(
        b"literal-dataremaining"
    )

    assert connection.receive_bytes(
        12
    ) == b"literal-data"

    assert connection.receive_bytes(
        9
    ) == b"remaining"


def test_text_connection_receives_bytes_after_line():
    connection = TextConnection()

    connection.socket = FakeSocket(
        (
            b"A100 APPEND archive {4}\r\n"
            b"mail"
            b"A101 NOOP\r\n"
        )
    )

    assert connection.receive_line() == (
        "A100 APPEND archive {4}"
    )

    assert connection.receive_bytes(
        4
    ) == b"mail"

    assert connection.receive_line() == (
        "A101 NOOP"
    )


def test_text_connection_receives_zero_bytes():
    connection = TextConnection()

    connection.socket = FakeSocket(
        b"remaining"
    )

    assert connection.receive_bytes(
        0
    ) == b""

    assert connection.receive_bytes(
        9
    ) == b"remaining"


def test_text_connection_returns_none_on_incomplete_bytes():
    connection = TextConnection()

    connection.socket = FakeSocket(
        b"short"
    )

    assert connection.receive_bytes(
        10
    ) is None


def test_text_connection_reconnect_closes_socket_and_clears_buffer(
    monkeypatch,
):
    first_socket = FakeSocket(
        b"220 first.example\r\nOLD-DATA\r\n"
    )
    second_socket = FakeSocket(
        b"220 second.example\r\n"
    )

    sockets = iter([first_socket, second_socket])

    monkeypatch.setattr(
        "garlicsmtp.network.text.connection.socket.create_connection",
        lambda *args, **kwargs: next(sockets),
    )

    connection = TextConnection()

    connection.connect("first.example", 25)

    assert connection.receive_line() == "220 first.example"

    connection.connect("second.example", 25)

    assert first_socket.closed is True
    assert connection.socket is second_socket

    assert connection.receive_line() == "220 second.example"

    connection.close()

    assert second_socket.closed is True
    assert connection.socket is None


def test_text_connection_rejects_oversized_line():
    class FakeSocket:
        def __init__(self):
            self.calls = 0

        def recv(self, size):
            self.calls += 1

            if self.calls > 20:
                raise AssertionError(
                    "Line size limit was not enforced"
                )

            return b"A" * 4096

    connection = TextConnection()
    connection.socket = FakeSocket()

    with pytest.raises(ValueError, match="line too long"):
        connection.receive_line()


def test_text_connection_rejects_oversized_buffered_line():
    class FakeSocket:
        def recv(self, size):
            raise AssertionError("Unexpected socket read")

    connection = TextConnection()
    connection.socket = FakeSocket()
    connection._buffer = b"A" * (64 * 1024 + 1) + b"\n"

    with pytest.raises(ValueError, match="line too long"):
        connection.receive_line()


def test_text_connection_accepts_line_at_limit():
    class FakeSocket:
        def recv(self, size):
            raise AssertionError("Unexpected socket read")

    connection = TextConnection()
    connection.socket = FakeSocket()
    connection._buffer = b"A" * (64 * 1024 - 1) + b"\n"

    assert connection.receive_line() == "A" * (64 * 1024 - 1)


def test_text_connection_rejects_incomplete_line_at_limit():
    class FakeSocket:
        def recv(self, size):
            raise AssertionError("Unexpected socket read")

    connection = TextConnection()
    connection.socket = FakeSocket()
    connection._buffer = b"A" * (64 * 1024)

    with pytest.raises(ValueError, match="line too long"):
        connection.receive_line()


def test_text_connection_rejects_oversized_line_with_newline():
    class FakeSocket:
        def recv(self, size):
            raise AssertionError("Unexpected socket read")

    connection = TextConnection()
    connection.socket = FakeSocket()
    connection._buffer = b"A" * (64 * 1024) + b"\n"

    with pytest.raises(ValueError, match="line too long"):
        connection.receive_line()


def test_receive_bytes_uses_bounded_socket_reads():
    class FakeSocket:
        def __init__(self):
            self.requested_sizes = []

        def recv(self, size):
            self.requested_sizes.append(size)
            return b"A" * min(size, 4096)

    fake_socket = FakeSocket()

    connection = TextConnection()
    connection.socket = fake_socket

    result = connection.receive_bytes(100_000)

    assert result == b"A" * 100_000
    assert fake_socket.requested_sizes
    assert max(fake_socket.requested_sizes) <= 4096


def test_receive_bytes_preserves_buffered_data():
    class FakeSocket:
        def recv(self, size):
            raise AssertionError("Unexpected socket read")

    connection = TextConnection()
    connection.socket = FakeSocket()
    connection._buffer = b"ABCDEFGHIJ"

    assert connection.receive_bytes(4) == b"ABCD"
    assert connection._buffer == b"EFGHIJ"


def test_receive_bytes_rejects_negative_size_without_reading():
    class FakeSocket:
        def recv(self, size):
            raise AssertionError("Unexpected socket read")

    connection = TextConnection()
    connection.socket = FakeSocket()

    with pytest.raises(ValueError):
        connection.receive_bytes(-1)


@pytest.mark.parametrize(
    "operation",
    [
        lambda connection: connection.receive_line(),
        lambda connection: connection.receive_bytes(4),
        lambda connection: connection.receive(),
        lambda connection: connection.send("TEST"),
        lambda connection: connection.send_bytes(b"TEST"),
    ],
    ids=[
        "receive_line",
        "receive_bytes",
        "receive",
        "send",
        "send_bytes",
    ],
)
def test_text_connection_rejects_operations_after_deadline(
    operation,
):
    from unittest.mock import Mock, patch

    fake_socket = Mock()

    with patch("time.monotonic", return_value=100.0):
        connection = TextConnection(
            connected_socket=fake_socket,
            max_session_duration=1800.0,
        )

    connection._buffer = b"TEST\r\n"

    with patch("time.monotonic", return_value=1900.0):
        with pytest.raises(
            TimeoutError,
            match="session deadline",
        ):
            operation(connection)

    fake_socket.recv.assert_not_called()
    fake_socket.sendall.assert_not_called()

    assert connection._buffer == b"TEST\r\n"


@pytest.mark.parametrize(
    "operation",
    [
        lambda connection: connection.receive_line(),
        lambda connection: connection.receive_bytes(8192),
    ],
    ids=["receive_line", "receive_bytes"],
)
def test_text_connection_deadline_during_receive(operation):
    from unittest.mock import Mock, patch

    now = 100.0
    fake_socket = Mock()

    def recv(size):
        nonlocal now

        now += 4.0
        return b"A" * min(size, 1024)

    fake_socket.recv.side_effect = recv

    with patch("time.monotonic", side_effect=lambda: now):
        connection = TextConnection(
            connected_socket=fake_socket,
            max_session_duration=10.0,
        )

        with pytest.raises(
            TimeoutError,
            match="session deadline",
        ):
            operation(connection)

    assert fake_socket.recv.call_count == 3

    timeouts = [
        call.args[0]
        for call in fake_socket.settimeout.call_args_list
    ]

    assert timeouts[-3:] == [10.0, 6.0, 2.0]


@pytest.mark.parametrize(
    "operation",
    [
        lambda connection: connection.send("TEST"),
        lambda connection: connection.send_bytes(b"TEST"),
    ],
    ids=["send", "send_bytes"],
)
def test_text_connection_deadline_during_send(operation):
    from unittest.mock import Mock, patch

    now = 100.0
    fake_socket = Mock()

    def sendall(data):
        nonlocal now
        now += 11.0

    fake_socket.sendall.side_effect = sendall

    with patch("time.monotonic", side_effect=lambda: now):
        connection = TextConnection(
            connected_socket=fake_socket,
            max_session_duration=10.0,
        )

        with pytest.raises(
            TimeoutError,
            match="session deadline",
        ):
            operation(connection)

    fake_socket.sendall.assert_called_once()
    fake_socket.settimeout.assert_called_with(10.0)


@pytest.mark.parametrize(
    "remaining, expected_timeout",
    [
        (60.0, 30.0),
        (15.0, 15.0),
        (0.5, 0.5),
    ],
)
def test_text_connection_uses_remaining_session_timeout(
    remaining,
    expected_timeout,
):
    from unittest.mock import Mock, patch

    fake_socket = Mock()
    fake_socket.recv.return_value = b"TEST\r\n"

    with patch("time.monotonic", return_value=100.0):
        connection = TextConnection(
            connected_socket=fake_socket,
            max_session_duration=100.0,
        )

    with patch(
        "time.monotonic",
        return_value=200.0 - remaining,
    ):
        assert connection.receive_line() == "TEST"

    fake_socket.settimeout.assert_called_with(
        expected_timeout
    )