# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import pytest
import threading

from garlicsmtp.core.pipeline import Pipeline
from garlicsmtp.smtp.server import SMTPServer
from garlicsmtp.application.address_policy import AddressPolicy


def build_pipeline() -> Pipeline:
    return Pipeline()


def test_smtp_server_start_stop():
    server = SMTPServer(
        host="127.0.0.1",
        port=0,
        pipeline=build_pipeline(),
    )

    server.start()

    assert server.running is True
    assert server.server.socket is not None

    server.stop()

    assert server.running is False
    assert server.server.socket is None


def test_smtp_server_tick_without_connection():
    server = SMTPServer(
        host="127.0.0.1",
        port=0,
        pipeline=build_pipeline(),
    )

    server.start()

    try:
        server.tick()
        assert server.running is True
    finally:
        server.stop()


class SpyLogger:

    def __init__(self):
        self.messages = []

    def info(self, message):
        self.messages.append(
            message
        )

    def warning(self, message):
        self.messages.append(
            message
        )

    def error(self, message):
        self.messages.append(
            message
        )


def test_smtp_server_uses_logger():
    logger = SpyLogger()

    server = SMTPServer(
        host="127.0.0.1",
        port=2530,
        logger=logger,
        pipeline=build_pipeline(),
    )

    server.start()

    try:
        assert (
            "SMTP Server listening on "
            "127.0.0.1:2530"
            in logger.messages
        )
    finally:
        server.stop()


def test_smtp_server_handles_connection_in_thread():
    entered = threading.Event()
    release = threading.Event()

    class FakeClient:

        def __init__(self):
            self.closed = False

        def close(self):
            self.closed = True

    class FakeTCPServer:

        def __init__(self):
            self.client = FakeClient()
            self.accepted = False

        def accept_once(self):
            if self.accepted:
                return None

            self.accepted = True

            return (
                self.client,
                ("127.0.0.1", 10000),
            )

        def stop(self):
            pass

    server = SMTPServer(
        host="127.0.0.1",
        port=2531,
        pipeline=build_pipeline(),
    )

    server.server = FakeTCPServer()
    server.running = True

    def fake_handle_connection(
        client,
        address,
    ):
        entered.set()
        release.wait(
            timeout=2
        )

    server.handle_connection = (
        fake_handle_connection
    )

    server.tick()

    assert entered.wait(
        timeout=1
    )

    assert (
        server.active_connections
        == 1
    )

    assert server.running is True

    release.set()

    for _ in range(100):
        if (
            server.active_connections
            == 0
        ):
            break

        threading.Event().wait(
            0.01
        )

    assert (
        server.active_connections
        == 0
    )

    assert (
        server.server.client.closed
        is True
    )


def test_smtp_server_connection_error_log_is_privacy_safe():
    logger = SpyLogger()

    server = SMTPServer(
        host="127.0.0.1",
        port=2532,
        logger=logger,
        pipeline=build_pipeline(),
    )

    class FakeClient:

        def __init__(self):
            self.closed = False

        def close(self):
            self.closed = True

    client = FakeClient()

    def fail_handle_connection(
        client,
        address,
    ):
        raise RuntimeError(
            "secret recipient "
            "bob@private.onion "
            "subject=Top Secret"
        )

    server.handle_connection = (
        fail_handle_connection
    )

    server._serve_connection(
        client,
        (
            "203.0.113.55",
            45123,
        ),
    )

    output = "\n".join(
        logger.messages
    )

    assert (
        "SMTP connection error "
        "[RuntimeError]"
        in output
    )

    assert (
        "203.0.113.55"
        not in output
    )

    assert (
        "45123"
        not in output
    )

    assert (
        "bob@private.onion"
        not in output
    )

    assert (
        "Top Secret"
        not in output
    )

    assert client.closed is True


def test_smtp_server_thread_name_does_not_expose_remote_address(
    monkeypatch,
):
    captured = {}

    class FakeClient:

        def close(self):
            pass

    class FakeTCPServer:

        def accept_once(self):
            return (
                FakeClient(),
                (
                    "203.0.113.77",
                    45678,
                ),
            )

    class FakeThread:

        def __init__(
            self,
            *,
            target,
            args,
            daemon,
            name,
        ):
            captured["name"] = name
            captured["target"] = target
            captured["args"] = args
            self._alive = False

        def start(self):
            pass

    monkeypatch.setattr(
        "garlicsmtp.smtp.server.threading.Thread",
        FakeThread,
    )

    server = SMTPServer(
        host="127.0.0.1",
        port=2533,
        pipeline=build_pipeline(),
    )

    server.server = FakeTCPServer()
    server.running = True

    server.tick()

    thread_name = captured[
        "name"
    ]

    assert (
        thread_name
        == "smtp-connection"
    )

    assert (
        "203.0.113.77"
        not in thread_name
    )

    assert (
        "45678"
        not in thread_name
    )


def test_smtp_server_passes_verifier_to_protocol(
    monkeypatch,
):
    verifier = object()
    decryptor = object()
    encryption_private_key = object()
    captured = {}

    class FakeClient:

        def settimeout(self, value):
            self.timeout = value

        def close(self):
            pass

    class FakeProtocol:

        def __init__(
            self,
            connection,
            *,
            hostname,
            pipeline,
            verifier,
            e2ee_capability,
            decryptor,
            encryption_private_key,
            address_policy,
        ):
            captured["connection"] = connection
            captured["hostname"] = hostname
            captured["pipeline"] = pipeline
            captured["verifier"] = verifier
            captured["e2ee_capability"] = (
                e2ee_capability
            )
            captured["decryptor"] = decryptor
            captured["encryption_private_key"] = (
                encryption_private_key
            )
            captured["address_policy"] = address_policy

        def serve(self):
            captured["served"] = True

    monkeypatch.setattr(
        "garlicsmtp.smtp.server.SMTPProtocol",
        FakeProtocol,
    )

    pipeline = build_pipeline()

    server = SMTPServer(
        host="127.0.0.1",
        port=0,
        hostname="test.onion",
        pipeline=pipeline,
        verifier=verifier,
        decryptor=decryptor,
        encryption_private_key=(
            encryption_private_key
        ),
    )

    client = FakeClient()

    server.handle_connection(
        client,
        ("127.0.0.1", 12345),
    )

    assert captured["hostname"] == "test.onion"
    assert captured["pipeline"] is pipeline
    assert captured["verifier"] is verifier
    assert (
        captured["e2ee_capability"]
        is None
    )
    assert captured["served"] is True
    assert captured["decryptor"] is decryptor
    assert (
        captured["encryption_private_key"]
        is encryption_private_key
    )
    assert captured["address_policy"] is None


def test_smtp_tick_cleans_up_when_thread_start_fails(
    monkeypatch,
):
    class FakeClient:
        def __init__(self):
            self.closed = False

        def close(self):
            self.closed = True

    class FakeTCPServer:
        def __init__(self, client):
            self.client = client

        def accept_once(self):
            return (
                self.client,
                ("127.0.0.1", 10000),
            )

    client = FakeClient()

    server = SMTPServer(
        host="127.0.0.1",
        port=0,
        pipeline=build_pipeline(),
    )

    server.server = FakeTCPServer(client)
    server.running = True

    def fail_thread_start(self):
        raise RuntimeError("thread start failed")

    monkeypatch.setattr(
        "garlicsmtp.smtp.server.threading.Thread.start",
        fail_thread_start,
    )

    with pytest.raises(
        RuntimeError,
        match="thread start failed",
    ):
        server.tick()

    assert client.closed is True
    assert server.active_connections == 0


def test_smtp_stop_closes_active_client_connections():
    entered = threading.Event()
    released = threading.Event()

    class FakeClient:
        def __init__(self):
            self.closed = False

        def close(self):
            self.closed = True
            released.set()

    class FakeTCPServer:
        def __init__(self, client):
            self.client = client
            self.accepted = False

        def accept_once(self):
            if self.accepted:
                return None

            self.accepted = True
            return (
                self.client,
                ("127.0.0.1", 10000),
            )

        def stop(self):
            pass

    client = FakeClient()

    server = SMTPServer(
        host="127.0.0.1",
        port=0,
        pipeline=build_pipeline(),
    )

    server.server = FakeTCPServer(client)
    server.running = True

    def fake_handle_connection(client_socket, address):
        entered.set()
        released.wait(timeout=5)

    server.handle_connection = fake_handle_connection

    server.tick()

    assert entered.wait(timeout=1)
    assert server.active_connections == 1

    server.stop()

    assert client.closed is True
    assert server.active_connections == 0


def test_smtp_tick_does_not_start_connection_after_stop():
    accept_entered = threading.Event()
    release_accept = threading.Event()

    class FakeClient:
        def __init__(self):
            self.closed = False

        def close(self):
            self.closed = True

    class FakeTCPServer:
        def __init__(self, client):
            self.client = client

        def accept_once(self):
            accept_entered.set()

            assert release_accept.wait(
                timeout=5
            )

            return (
                self.client,
                ("127.0.0.1", 10000),
            )

        def stop(self):
            pass

    client = FakeClient()

    server = SMTPServer(
        host="127.0.0.1",
        port=0,
        pipeline=build_pipeline(),
    )

    server.server = FakeTCPServer(client)
    server.running = True

    connection_started = threading.Event()

    def fake_handle_connection(
        client_socket,
        address,
    ):
        connection_started.set()

    server.handle_connection = (
        fake_handle_connection
    )

    tick_thread = threading.Thread(
        target=server.tick,
    )

    tick_thread.start()

    try:
        assert accept_entered.wait(
            timeout=2
        )

        server.stop()

    finally:
        release_accept.set()
        tick_thread.join(timeout=5)

    assert not tick_thread.is_alive()
    assert client.closed is True
    assert connection_started.is_set() is False
    assert server.active_connections == 0


def test_smtp_stop_handles_registered_thread_not_yet_started(
    monkeypatch,
):
    start_entered = threading.Event()
    release_start = threading.Event()

    class FakeClient:
        def __init__(self):
            self.closed = False

        def shutdown(self, how):
            pass

        def close(self):
            self.closed = True

    class FakeTCPServer:
        def __init__(self, client):
            self.client = client
            self.accepted = False

        def accept_once(self):
            if self.accepted:
                return None

            self.accepted = True

            return (
                self.client,
                ("127.0.0.1", 10000),
            )

        def stop(self):
            pass

    client = FakeClient()

    server = SMTPServer(
        host="127.0.0.1",
        port=0,
        pipeline=build_pipeline(),
    )

    server.server = FakeTCPServer(client)
    server.running = True

    original_start = threading.Thread.start

    def delayed_start(self):
        if self.name == "smtp-connection":
            start_entered.set()

            assert release_start.wait(
                timeout=5
            )

        return original_start(self)

    monkeypatch.setattr(
        "garlicsmtp.smtp.server.threading.Thread.start",
        delayed_start,
    )

    tick_thread = threading.Thread(
        target=server.tick,
        name="smtp-tick-test",
    )

    tick_thread.start()

    stop_finished = threading.Event()
    stop_errors = []

    def stop_server():
        try:
            server.stop()
        except Exception as exc:
            stop_errors.append(exc)
        finally:
            stop_finished.set()

    stop_thread = threading.Thread(
        target=stop_server,
        name="smtp-stop-test",
    )

    try:
        assert start_entered.wait(timeout=2)

        stop_thread.start()

        # stop() deve attendere che thread.start()
        # abbia completato la fase protetta dal lock.
        assert not stop_finished.wait(timeout=0.1)

    finally:
        release_start.set()
        tick_thread.join(timeout=5)

        if stop_thread.ident is not None:
            stop_thread.join(timeout=5)

    assert not tick_thread.is_alive()
    assert not stop_thread.is_alive()
    assert stop_finished.is_set()
    assert stop_errors == []
    assert client.closed is True
    assert server.active_connections == 0


def test_smtp_server_rejects_connection_when_limit_reached():
    entered = threading.Event()
    release = threading.Event()

    class FakeClient:
        def __init__(self):
            self.closed = False

        def close(self):
            self.closed = True

    class FakeTCPServer:
        def __init__(self):
            self.clients = [
                FakeClient(),
                FakeClient(),
            ]

        def accept_once(self):
            if not self.clients:
                return None

            return (
                self.clients.pop(0),
                ("127.0.0.1", 10000),
            )

        def stop(self):
            pass

    server = SMTPServer(
        host="127.0.0.1",
        port=0,
        pipeline=build_pipeline(),
        max_connections=1,
    )

    fake_tcp = FakeTCPServer()
    first, second = fake_tcp.clients
    server.server = fake_tcp
    server.running = True

    def fake_handle_connection(client, address):
        entered.set()
        release.wait(timeout=5)

    server.handle_connection = fake_handle_connection

    try:
        server.tick()

        assert entered.wait(timeout=1)
        assert server.active_connections == 1

        server.tick()

        assert second.closed is True
        assert first.closed is False
        assert server.active_connections == 1

    finally:
        release.set()
        server.stop()


def test_smtp_server_reuses_slot_after_connection_ends():
    entered = threading.Event()
    release = threading.Event()

    class FakeClient:
        def __init__(self):
            self.closed = False

        def close(self):
            self.closed = True

    class FakeTCPServer:
        def __init__(self):
            self.clients = [FakeClient(), FakeClient()]

        def accept_once(self):
            if not self.clients:
                return None
            return self.clients.pop(0), ("127.0.0.1", 10000)

        def stop(self):
            pass

    server = SMTPServer(
        pipeline=build_pipeline(),
        max_connections=1,
    )

    fake_tcp = FakeTCPServer()
    first, second = fake_tcp.clients
    server.server = fake_tcp
    server.running = True

    def fake_handle_connection(client, address):
        entered.set()
        release.wait(timeout=5)

    server.handle_connection = fake_handle_connection

    try:
        server.tick()
        assert entered.wait(timeout=1)
        assert server.active_connections == 1

        release.set()

        for _ in range(100):
            if server.active_connections == 0:
                break
            threading.Event().wait(0.01)

        assert server.active_connections == 0
        assert first.closed is True

        entered.clear()
        server.tick()

        assert entered.wait(timeout=1)
        assert second.closed is True

    finally:
        release.set()
        server.stop()


@pytest.mark.parametrize(
    "invalid_limit",
    [0, -1, 1.5, "32", None, True, False],
)
def test_smtp_server_rejects_invalid_connection_limits(invalid_limit):
    with pytest.raises(
        ValueError,
        match="max_connections must be a positive integer",
    ):
        SMTPServer(
            pipeline=build_pipeline(),
            max_connections=invalid_limit,
        )


def test_smtp_server_sets_timeout_on_accepted_client():
    class FakeClient:
        def __init__(self):
            self.timeout = None
            self.closed = False

        def settimeout(self, value):
            self.timeout = value

        def close(self):
            self.closed = True

    class FakeProtocol:
        def __init__(self, connection, **kwargs):
            self.connection = connection

        def serve(self):
            assert self.connection.client.timeout == 30.0

    client = FakeClient()

    server = SMTPServer(
        pipeline=build_pipeline(),
        client_timeout=30.0,
    )

    server.handle_connection = server.handle_connection

    with pytest.MonkeyPatch.context() as monkeypatch:
        monkeypatch.setattr(
            "garlicsmtp.smtp.server.SMTPProtocol",
            FakeProtocol,
        )

        server.handle_connection(
            client,
            ("127.0.0.1", 10000),
        )


def test_smtp_server_closes_client_and_releases_slot_on_timeout():
    import socket

    class TimeoutClient:
        def __init__(self):
            self.timeout = None
            self.closed = False
            self.sent = b""

        def settimeout(self, value):
            self.timeout = value

        def sendall(self, data):
            self.sent += data

        def recv(self, size):
            raise socket.timeout("simulated idle timeout")

        def close(self):
            self.closed = True

    class FakeTCPServer:
        def __init__(self, client):
            self.client = client
            self.accepted = False

        def accept_once(self):
            if self.accepted:
                return None

            self.accepted = True
            return self.client, ("127.0.0.1", 10000)

        def stop(self):
            pass

    client = TimeoutClient()
    logger = SpyLogger()

    server = SMTPServer(
        pipeline=build_pipeline(),
        logger=logger,
        max_connections=1,
        client_timeout=30.0,
    )

    server.server = FakeTCPServer(client)
    server.running = True

    try:
        server.tick()

        for _ in range(100):
            if client.closed and server.active_connections == 0:
                break
            threading.Event().wait(0.01)

        assert client.timeout == 30.0
        assert client.closed is True
        assert server.active_connections == 0
        assert client.sent.startswith(b"220 ")

        log_output = "\n".join(logger.messages)
        assert "simulated idle timeout" not in log_output
        assert "127.0.0.1" not in log_output

    finally:
        server.stop()


@pytest.mark.parametrize(
    "invalid_timeout",
    [
        0,
        -1,
        -0.5,
        float("nan"),
        float("inf"),
        float("-inf"),
        None,
        "30",
        True,
        False,
    ],
)
def test_smtp_server_rejects_invalid_client_timeout(invalid_timeout):
    with pytest.raises(
        ValueError,
        match="client_timeout must be a positive finite number",
    ):
        SMTPServer(
            pipeline=build_pipeline(),
            client_timeout=invalid_timeout,
        )


def test_smtp_server_assigns_absolute_session_deadline(monkeypatch):
    from unittest.mock import patch

    monkeypatch.setattr(
        "garlicsmtp.smtp.server.time.monotonic",
        lambda: 100.0,
    )

    class FakeClient:
        def __init__(self):
            self.timeout = None

        def settimeout(self, value):
            self.timeout = value

    client = FakeClient()

    server = SMTPServer(
        pipeline=build_pipeline(),
        client_timeout=30.0,
        session_timeout=300.0,
    )

    with (
        patch("garlicsmtp.smtp.server.SMTPConnection") as connection_class,
        patch("garlicsmtp.smtp.server.SMTPProtocol") as protocol_class,
    ):
        server.handle_connection(
            client,
            ("127.0.0.1", 10000),
        )

    assert connection_class.call_args.kwargs == {
        "deadline": 400.0,
        "idle_timeout": 30.0,
    }
    protocol_class.return_value.serve.assert_called_once()


def test_smtp_server_releases_slot_when_session_deadline_expires(
    monkeypatch,
):
    from unittest.mock import patch

    class StreamingClient:
        def __init__(self):
            self.closed = threading.Event()
            self.timeouts = []
            self.recv_calls = 0

        def settimeout(self, value):
            self.timeouts.append(value)

        def sendall(self, data):
            pass

        def recv(self, size):
            self.recv_calls += 1
            clock[0] = 401.0
            return b"NOOP\r\n"

        def close(self):
            self.closed.set()

    class FakeTCPServer:
        def __init__(self, client):
            self.client = client
            self.accepted = False

        def accept_once(self):
            if self.accepted:
                return None

            self.accepted = True
            return self.client, ("127.0.0.1", 10000)

        def stop(self):
            pass

    client = StreamingClient()
    server = SMTPServer(
        pipeline=build_pipeline(),
        logger=SpyLogger(),
        max_connections=1,
        client_timeout=30.0,
        session_timeout=300.0,
    )

    server.server = FakeTCPServer(client)
    server.running = True

    clock = [100.0]

    def fake_monotonic():
        return clock[0]

    with patch(
        "garlicsmtp.smtp.server.time.monotonic",
        fake_monotonic,
    ):
        try:
            server.tick()

            assert client.closed.wait(timeout=2.0)
            assert client.recv_calls >= 1

            for _ in range(100):
                if server.active_connections == 0:
                    break
                threading.Event().wait(0.01)

            assert server.active_connections == 0
        finally:
            server.stop()


@pytest.mark.parametrize(
    "invalid_timeout",
    [
        0,
        -1,
        -0.5,
        float("nan"),
        float("inf"),
        float("-inf"),
        None,
        "300",
        True,
        False,
    ],
)
def test_smtp_server_rejects_invalid_session_timeout(
    invalid_timeout,
):
    with pytest.raises(
        ValueError,
        match="session_timeout must be a positive finite number",
    ):
        SMTPServer(
            pipeline=build_pipeline(),
            session_timeout=invalid_timeout,
        )