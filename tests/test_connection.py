# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import pytest

from garlicsmtp.smtp.connection import SMTPConnection
from garlicsmtp.smtp.datareceiver import SMTPDataReceiver


class FakeSocket:
    def __init__(self):
        self.sent = b""
        self.buffer = []

    def sendall(self, data):
        self.sent += data

    def recv(self, size):
        if self.buffer:
            return self.buffer.pop(0)

        return b""

    def close(self):
        pass


def test_connection_send():
    sock = FakeSocket()

    conn = SMTPConnection(
        sock,
        ("127.0.0.1", 2525),
    )

    conn.send(b"hello")

    assert sock.sent == b"hello"


def test_connection_receive():
    sock = FakeSocket()

    sock.buffer.append(
        b"EHLO test.onion\r\n"
    )

    conn = SMTPConnection(
        sock,
        ("127.0.0.1", 2525),
    )

    assert conn.receive_line() == "EHLO test.onion"


def test_connection_ip():
    conn = SMTPConnection(
        FakeSocket(),
        ("10.0.0.1", 5000),
    )

    assert conn.ip == "10.0.0.1"
    assert conn.port == 5000


def test_connection_rejects_oversized_line():
    sock = FakeSocket()
    sock.buffer.append(b"A" * (64 * 1024 + 1))

    conn = SMTPConnection(
        sock,
        ("127.0.0.1", 2525),
    )

    with pytest.raises(
        ValueError,
        match="SMTP line too long",
    ):
        conn.receive_line()


def test_data_receiver_rejects_message_over_two_mib():
    receiver = SMTPDataReceiver()

    receiver.append("A" * (1024 * 1024))
    receiver.append("B" * (1024 * 1024 - 1))

    # Esattamente 2 MiB, incluso il separatore.
    assert len(receiver.body().encode("utf-8")) == 2_097_152

    with pytest.raises(
        ValueError,
        match="SMTP message too large",
    ):
        receiver.append("C")


def test_smtp_connection_enforces_absolute_deadline_during_recv(
    monkeypatch,
):
    import time

    class TimedSocket:
        def __init__(self):
            self.timeouts = []

        def settimeout(self, value):
            self.timeouts.append(value)

        def recv(self, size):
            return b"EHLO example.onion\r\n"

    sock = TimedSocket()

    # Il tempo corrente è 101; la scadenza è 105.
    monkeypatch.setattr(time, "monotonic", lambda: 101.0)

    conn = SMTPConnection(
        sock,
        ("127.0.0.1", 2525),
        deadline=105.0,
    )

    assert conn.receive_line() == "EHLO example.onion"
    assert sock.timeouts == [4.0]


def test_smtp_connection_preserves_idle_timeout_with_distant_deadline(
    monkeypatch,
):
    import time

    class TimedSocket:
        def __init__(self):
            self.timeouts = []

        def settimeout(self, value):
            self.timeouts.append(value)

        def recv(self, size):
            return b"EHLO example.onion\r\n"

    sock = TimedSocket()

    monkeypatch.setattr(time, "monotonic", lambda: 100.0)

    conn = SMTPConnection(
        sock,
        ("127.0.0.1", 2525),
        deadline=1000.0,
        idle_timeout=30.0,
    )

    assert conn.receive_line() == "EHLO example.onion"
    assert sock.timeouts == [30.0]


def test_smtp_connection_rejects_expired_deadline_before_recv(
    monkeypatch,
):
    import time

    class TimedSocket:
        def __init__(self):
            self.recv_called = False
            self.timeouts = []

        def settimeout(self, value):
            self.timeouts.append(value)

        def recv(self, size):
            self.recv_called = True
            return b"EHLO example.onion\r\n"

    monkeypatch.setattr(time, "monotonic", lambda: 106.0)

    sock = TimedSocket()

    conn = SMTPConnection(
        sock,
        ("127.0.0.1", 2525),
        deadline=105.0,
        idle_timeout=30.0,
    )

    with pytest.raises(
        TimeoutError,
        match="SMTP session deadline exceeded",
    ):
        conn.receive_line()

    assert sock.recv_called is False
    assert sock.timeouts == []


def test_smtp_connection_rejects_buffered_line_after_deadline(
    monkeypatch,
):
    import time

    class FakeClient:
        def __init__(self):
            self.recv_calls = 0

        def settimeout(self, value):
            pass

        def recv(self, size):
            self.recv_calls += 1
            return b"NOOP\r\nNOOP\r\n"

    clock = [100.0]
    monkeypatch.setattr(
        time,
        "monotonic",
        lambda: clock[0],
    )

    client = FakeClient()
    conn = SMTPConnection(
        client,
        ("127.0.0.1", 2525),
        deadline=105.0,
        idle_timeout=30.0,
    )

    assert conn.receive_line() == "NOOP"
    assert client.recv_calls == 1

    clock[0] = 106.0

    with pytest.raises(
        TimeoutError,
        match="SMTP session deadline exceeded",
    ):
        conn.receive_line()

    assert client.recv_calls == 1


def test_smtp_connection_limits_send_to_remaining_session_time(
    monkeypatch,
):
    import time

    class TimedSocket:
        def __init__(self):
            self.timeouts = []
            self.sent = []

        def settimeout(self, value):
            self.timeouts.append(value)

        def sendall(self, data):
            self.sent.append(data)

    monkeypatch.setattr(time, "monotonic", lambda: 104.0)

    sock = TimedSocket()
    conn = SMTPConnection(
        sock,
        ("127.0.0.1", 2525),
        deadline=105.0,
        idle_timeout=30.0,
    )

    conn.send(b"250 OK\r\n")

    assert sock.timeouts == [1.0]
    assert sock.sent == [b"250 OK\r\n"] 


def test_smtp_connection_rejects_send_after_deadline(
    monkeypatch,
):
    import time

    class TimedSocket:
        def __init__(self):
            self.timeouts = []
            self.sent = []

        def settimeout(self, value):
            self.timeouts.append(value)

        def sendall(self, data):
            self.sent.append(data)

    monkeypatch.setattr(
        time,
        "monotonic",
        lambda: 106.0,
    )

    sock = TimedSocket()

    conn = SMTPConnection(
        sock,
        ("127.0.0.1", 2525),
        deadline=105.0,
        idle_timeout=30.0,
    )

    with pytest.raises(
        TimeoutError,
        match="SMTP session deadline exceeded",
    ):
        conn.send(b"250 OK\r\n")

    assert sock.timeouts == []
    assert sock.sent == []