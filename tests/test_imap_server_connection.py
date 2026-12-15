# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import threading
import pytest

from garlicsmtp.storage.store import MessageStore
from garlicsmtp.security.auth import MemoryAuthenticator
from garlicsmtp.imap.server import (
    IMAPConnectionHandler,
    IMAPServer,
)


class FakeConnection:

    def __init__(self):
        self.lines = [
            "A001 CAPABILITY",
            "A002 NOOP",
            "A003 LOGOUT",
        ]

        self.sent = []
        self.closed = False

    def receive_line(self):
        if not self.lines:
            return None

        return self.lines.pop(0)

    def send(self, text):
        self.sent.append(text)

    def close(self):
        self.closed = True

    def send_bytes(
        self,
        data,
    ):
        self.sent.append(data)


def test_imap_server_handles_connection():

    server = IMAPServer()

    connection = FakeConnection()

    server.running = True

    server.connection_factory = (
        lambda connected_socket: connection
    )

    server._serve_connection(
        object(),
        ("127.0.0.1", 10000),
    )

    assert connection.sent == [
        "* OK IMAP ready\r\n",
                (
            "* CAPABILITY "
            "IMAP4rev1 "
            "UIDPLUS "
            "UNSELECT "
            "MOVE "
            "NAMESPACE "
            "ID "
            "ENABLE "
            "IDLE\r\n"
        ),
        (
            "A001 OK "
            "CAPABILITY completed\r\n"
        ),
        "A002 OK NOOP completed\r\n",
        "* BYE Logging out\r\n",
        "A003 OK LOGOUT completed\r\n",
    ]

    assert connection.closed is True


class FakeAppendConnection:
    def __init__(
        self,
        lines,
        literal,
    ):
        self.lines = list(lines)
        self.literal = literal
        self.sent = []
        self.closed = False
        self.received_sizes = []

    def receive_line(self):
        if not self.lines:
            return None

        return self.lines.pop(0)

    def receive_bytes(
        self,
        size,
    ):
        self.received_sizes.append(
            size
        )

        if len(self.literal) < size:
            return None

        result = self.literal[:size]

        self.literal = self.literal[
            size:
        ]

        return result

    def send(
        self,
        value,
    ):
        self.sent.append(
            value
        )

    def close(self):
        self.closed = True


def test_imap_server_handles_append_literal(
    message,
):
    literal = (
        b"From: alice@test.onion\r\n"
        b"To: bob@test.onion\r\n"
        b"Subject: APPEND test\r\n"
        b"\r\n"
        b"Stored through IMAP."
    )

    store = MessageStore()

    store.save_entry(
        "archive@test.onion",
        message,
    )

    connection = FakeAppendConnection(
        [
            "A001 LOGIN alice secret",
            (
                'A002 APPEND '
                '"archive@test.onion" '
                f"{{{len(literal)}}}"
            ),
            "A003 LOGOUT",
        ],
        literal,
    )

    server = IMAPServer(
        authenticator=MemoryAuthenticator(
            {
                "alice": "secret",
            }
        ),
        store=store,
    )

    server.running = True

    server.connection_factory = (
        lambda connected_socket: (
            connection
        )
    )

    server._serve_connection(
        object(),
        ("127.0.0.1", 10000),
    )

    assert connection.received_sizes == [
        len(literal),
    ]

    assert (
        "+ Ready for literal data\r\n"
        in connection.sent
    )

    assert any(
        (
            "A002 OK "
            "[APPENDUID 1 2] "
            "APPEND completed"
        )
        in sent
        for sent in connection.sent
    )

    mailbox = store.open_mailbox(
        "archive@test.onion"
    )

    appended = mailbox.get_by_uid(
        2
    )

    assert appended is not None

    assert appended.message.body == (
        "Stored through IMAP."
    )


def test_imap_server_handles_non_synchronizing_append(
    message,
):
    literal = (
        b"Subject: Draft\r\n"
        b"\r\n"
        b"Draft body"
    )

    store = MessageStore()

    store.save_entry(
        "archive@test.onion",
        message,
    )

    connection = FakeAppendConnection(
        [
            "A001 LOGIN alice secret",
            (
                'A002 APPEND '
                '"archive@test.onion" '
                f"{{{len(literal)}+}}"
            ),
            "A003 LOGOUT",
        ],
        literal,
    )

    server = IMAPServer(
        authenticator=MemoryAuthenticator(
            {
                "alice": "secret",
            }
        ),
        store=store,
    )

    server.running = True

    server.connection_factory = (
        lambda connected_socket: (
            connection
        )
    )

    server._serve_connection(
        object(),
        ("127.0.0.1", 10000),
    )

    assert connection.received_sizes == [
        len(literal),
    ]

    assert (
        "+ Ready for literal data\r\n"
        not in connection.sent
    )

    assert any(
        (
            "A002 OK "
            "[APPENDUID 1 2] "
            "APPEND completed"
        )
        in sent
        for sent in connection.sent
    )


def test_imap_server_handles_multiappend(
    message,
):
    first_literal = (
        b"Subject: First\r\n"
        b"\r\n"
        b"First body"
    )

    second_literal = (
        b"Subject: Second\r\n"
        b"\r\n"
        b"Second body"
    )

    combined_literals = (
        first_literal
        + second_literal
    )

    store = MessageStore()

    store.save_entry(
        "archive@test.onion",
        message,
    )

    connection = FakeAppendConnection(
        [
            "A001 LOGIN alice secret",
            (
                'A002 APPEND '
                '"archive@test.onion" '
                f"{{{len(first_literal)}}} "
                f"{{{len(second_literal)}}}"
            ),
            "A003 LOGOUT",
        ],
        combined_literals,
    )

    server = IMAPServer(
        authenticator=MemoryAuthenticator(
            {
                "alice": "secret",
            }
        ),
        store=store,
    )

    server.running = True

    server.connection_factory = (
        lambda connected_socket: (
            connection
        )
    )

    server._serve_connection(
        object(),
        ("127.0.0.1", 10000),
    )

    assert connection.received_sizes == [
        len(first_literal),
        len(second_literal),
    ]

    assert connection.sent.count(
        "+ Ready for literal data\r\n"
    ) == 2

    assert any(
        (
            "A002 OK "
            "[APPENDUID 1 2,3] "
            "APPEND completed"
        )
        in sent
        for sent in connection.sent
    )

    mailbox = store.open_mailbox(
        "archive@test.onion"
    )

    first = mailbox.get_by_uid(2)
    second = mailbox.get_by_uid(3)

    assert first is not None
    assert second is not None

    assert first.message.body == (
        "First body"
    )

    assert second.message.body == (
        "Second body"
    )


def test_imap_server_handles_multiappend_mixed_literal_modes(
    message,
):
    first_literal = (
        b"Subject: First\r\n"
        b"\r\n"
        b"First body"
    )

    second_literal = (
        b"Subject: Second\r\n"
        b"\r\n"
        b"Second body"
    )

    store = MessageStore()

    store.save_entry(
        "archive@test.onion",
        message,
    )

    connection = FakeAppendConnection(
        [
            "A001 LOGIN alice secret",
            (
                'A002 APPEND '
                '"archive@test.onion" '
                f"{{{len(first_literal)}+}} "
                f"{{{len(second_literal)}}}"
            ),
            "A003 LOGOUT",
        ],
        first_literal + second_literal,
    )

    server = IMAPServer(
        authenticator=MemoryAuthenticator(
            {
                "alice": "secret",
            }
        ),
        store=store,
    )

    server.running = True

    server.connection_factory = (
        lambda connected_socket: (
            connection
        )
    )

    server._serve_connection(
        object(),
        ("127.0.0.1", 10000),
    )

    assert connection.received_sizes == [
        len(first_literal),
        len(second_literal),
    ]

    assert connection.sent.count(
        "+ Ready for literal data\r\n"
    ) == 1

    assert any(
        (
            "A002 OK "
            "[APPENDUID 1 2,3] "
            "APPEND completed"
        )
        in sent
        for sent in connection.sent
    )


def test_imap_idle_receives_store_exists_notification(
    message,
):
    store = MessageStore()

    store.create_mailbox(
        "bob@test.onion"
    )

    connection = FakeConnection()

    connection.lines = [
        "A001 LOGIN alice secret",
        'A002 SELECT "bob@test.onion"',
        "A003 IDLE",
    ]

    server = IMAPServer(
        authenticator=MemoryAuthenticator(
            {
                "alice": "secret",
            }
        ),
        store=store,
    )

    server.connection_factory = (
        lambda connected_socket: connection
    )

    context = server._create_connection_context(
        object()
    )

    handler = IMAPConnectionHandler(
        server,
        context,
    )

    assert handler.process_iteration() is True
    assert handler.process_iteration() is True
    assert handler.process_iteration() is True

    store.save(
        "bob@test.onion",
        message,
    )

    handler._send_idle_notifications()

    assert connection.sent[-1] == (
        "* 1 EXISTS\r\n"
    )

    server.store_event_sink.remove(
        context.store_event_adapter
    )


def test_imap_server_closes_socket_when_context_creation_fails(
    monkeypatch,
):
    class FakeSocket:
        def __init__(self):
            self.closed = False

        def close(self):
            self.closed = True

    server = IMAPServer()
    client_socket = FakeSocket()
    current = threading.current_thread()

    with server._threads_lock:
        server._connection_threads.add(current)

    def fail_context_creation(sock):
        raise RuntimeError("context creation failed")

    monkeypatch.setattr(
        server,
        "_create_connection_context",
        fail_context_creation,
    )

    try:
        with pytest.raises(
            RuntimeError,
            match="context creation failed",
        ):
            server._serve_connection(
                client_socket,
                ("127.0.0.1", 10000),
            )

        assert client_socket.closed is True
        assert server.active_connections == 0

    finally:
        with server._threads_lock:
            server._connection_threads.discard(current)


def test_imap_tick_cleans_up_when_thread_start_fails(
    monkeypatch,
):
    class FakeSocket:
        def __init__(self):
            self.closed = False

        def close(self):
            self.closed = True

    class FakeTCPServer:
        def __init__(self, client_socket):
            self.client_socket = client_socket

        def accept_once(self):
            return (
                self.client_socket,
                ("127.0.0.1", 10000),
            )

    client_socket = FakeSocket()
    server = IMAPServer()
    server.server = FakeTCPServer(client_socket)
    server.running = True

    def fail_thread_start(self):
        raise RuntimeError("thread start failed")

    monkeypatch.setattr(
        "garlicsmtp.imap.server.threading.Thread.start",
        fail_thread_start,
    )

    with pytest.raises(
        RuntimeError,
        match="thread start failed",
    ):
        server.tick()

    assert client_socket.closed is True
    assert server.active_connections == 0


import pytest


@pytest.mark.parametrize(
    "command",
    [
        "A1 APPEND INBOX {2097153}",
        "A1 APPEND INBOX {2097153+}",
        "A1 APPEND INBOX {1500000} {600000}",
    ],
)
def test_imap_handler_rejects_oversized_append_before_read(
    command,
):
    from unittest.mock import Mock

    from garlicsmtp.imap.server import (
        IMAPConnectionContext,
        IMAPConnectionHandler,
    )

    connection = Mock()
    connection.receive_line.return_value = command

    protocol = Mock()
    idle = Mock()
    idle.active = False
    idle.has_notifications.return_value = False

    context = IMAPConnectionContext(
        connection=connection,
        protocol=protocol,
        idle=idle,
        store_event_adapter=Mock(),
    )

    server = Mock()
    handler = IMAPConnectionHandler(server, context)

    assert handler.process_iteration() is False

    connection.receive_bytes.assert_not_called()
    server._send_continuation.assert_not_called()

    replies = server._send_replies.call_args.args[1]
    assert len(replies) == 1


def test_imap_handler_keeps_session_on_invalid_append():
    from unittest.mock import Mock

    from garlicsmtp.imap.server import (
        IMAPConnectionContext,
        IMAPConnectionHandler,
    )

    connection = Mock()
    connection.receive_line.return_value = "A1 APPEND INBOX"

    protocol = Mock()
    idle = Mock()
    idle.active = False
    idle.has_notifications.return_value = False

    context = IMAPConnectionContext(
        connection=connection,
        protocol=protocol,
        idle=idle,
        store_event_adapter=Mock(),
    )

    server = Mock()
    handler = IMAPConnectionHandler(server, context)

    assert handler.process_iteration() is True

    connection.receive_bytes.assert_not_called()
    server._send_continuation.assert_not_called()
    protocol.append_literals.assert_not_called()
    server._send_replies.assert_called_once()


def test_imap_handler_closes_on_invalid_nonsync_append():
    from unittest.mock import Mock

    from garlicsmtp.imap.server import (
        IMAPConnectionContext,
        IMAPConnectionHandler,
    )

    connection = Mock()
    connection.receive_line.return_value = (
        "A1 APPEND INBOX {10+} INVALID"
    )

    protocol = Mock()
    idle = Mock()
    idle.active = False
    idle.has_notifications.return_value = False

    context = IMAPConnectionContext(
        connection=connection,
        protocol=protocol,
        idle=idle,
        store_event_adapter=Mock(),
    )

    server = Mock()
    handler = IMAPConnectionHandler(server, context)

    assert handler.process_iteration() is False

    connection.receive_bytes.assert_not_called()
    server._send_continuation.assert_not_called()
    protocol.append_literals.assert_not_called()
    server._send_replies.assert_called_once()


def test_imap_server_enables_absolute_session_deadline():
    from unittest.mock import Mock, patch

    server = IMAPServer()
    client_socket = Mock()

    with patch("time.monotonic", return_value=100.0):
        connection = server._create_connection(
            client_socket
        )

    try:
        assert connection.max_session_duration == 1800.0
        assert connection._deadline == 1900.0
    finally:
        connection.close()


def test_imap_server_releases_resources_on_session_deadline():
    from unittest.mock import Mock, patch

    now = 100.0
    server = IMAPServer()
    server.running = True

    client_socket = Mock()
    current = threading.current_thread()

    def recv(size):
        nonlocal now

        if now == 100.0:
            now = 1900.0
            return b"A001 NOOP\r\n"

        return b""

    client_socket.recv.side_effect = recv

    with server._threads_lock:
        server._connection_threads.add(current)

    try:
        with (
            patch("time.monotonic", side_effect=lambda: now),
            patch.object(
                server.store_event_sink,
                "add",
                wraps=server.store_event_sink.add,
            ) as add_adapter,
            patch.object(
                server.store_event_sink,
                "remove",
                wraps=server.store_event_sink.remove,
            ) as remove_adapter,
        ):
            server._serve_connection(
                client_socket,
                ("127.0.0.1", 10000),
            )

            add_adapter.assert_called_once()
            remove_adapter.assert_called_once_with(
                add_adapter.call_args.args[0]
            )

        client_socket.close.assert_called_once()
        client_socket.recv.assert_called_once()

        assert server.active_connections == 0

        assert not any(
            b"A001 OK" in call.args[0]
            for call in client_socket.sendall.call_args_list
        )

    finally:
        with server._threads_lock:
            server._connection_threads.discard(current)


def test_imap_idle_cannot_bypass_session_deadline():
    from unittest.mock import Mock, patch

    now = 100.0

    server = IMAPServer(
        authenticator=MemoryAuthenticator(
            {"alice": "secret"}
        )
    )

    server.running = True
    server.store.create_mailbox("bob@test.onion")

    client_socket = Mock()
    current = threading.current_thread()

    commands = iter([
        b"A001 LOGIN alice secret\r\n",
        b'A002 SELECT "bob@test.onion"\r\n',
        b"A003 IDLE\r\n",
    ])

    def recv(size):
        nonlocal now

        command = next(commands, None)

        if command is not None:
            now += 10.0
            return command

        now = 1900.0
        return b"DONE\r\n"

    client_socket.recv.side_effect = recv

    with server._threads_lock:
        server._connection_threads.add(current)

    try:
        with patch(
            "time.monotonic",
            side_effect=lambda: now,
        ):
            server._serve_connection(
                client_socket,
                ("127.0.0.1", 10000),
            )

        sent = [
            call.args[0]
            for call in client_socket.sendall.call_args_list
        ]

        assert b"+ idling\r\n" in sent

        assert not any(
            b"A003 OK" in response
            for response in sent
        )

        assert client_socket.recv.call_count == 4

        client_socket.close.assert_called_once()

        assert server.active_connections == 0

    finally:
        with server._threads_lock:
            server._connection_threads.discard(current)


@pytest.mark.parametrize(
    "failure",
    [OSError, ValueError],
)
def test_imap_server_recovers_after_authentication_error(
    monkeypatch,
    failure,
):
    authenticator = MemoryAuthenticator(
        {"alice": "secret"}
    )

    original_authenticate = authenticator.authenticate
    attempts = []

    def authenticate(username, password):
        attempts.append(username)

        if len(attempts) == 1:
            raise failure("Sensitive internal diagnostic")

        return original_authenticate(
            username,
            password,
        )

    monkeypatch.setattr(
        authenticator,
        "authenticate",
        authenticate,
    )

    server = IMAPServer(
        authenticator=authenticator,
    )

    connection = FakeConnection()

    connection.lines = [
        "A001 LOGIN alice secret",
        'A002 LIST "" "*"',
        "A003 NOOP",
        "A004 LOGIN alice secret",
        "A005 LOGOUT",
    ]

    server.running = True
    server.connection_factory = (
        lambda connected_socket: connection
    )

    server._serve_connection(
        object(),
        ("127.0.0.1", 10000),
    )

    assert connection.sent == [
        "* OK IMAP ready\r\n",
        "A001 NO Authentication failed\r\n",
        "A002 NO Authentication required\r\n",
        "A003 OK NOOP completed\r\n",
        "A004 OK LOGIN completed\r\n",
        "* BYE Logging out\r\n",
        "A005 OK LOGOUT completed\r\n",
    ]

    assert attempts == ["alice", "alice"]
    assert connection.closed is True
    assert server.active_connections == 0