# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import pytest

from garlicsmtp.transport.smtp.connection import SMTPConnection
from garlicsmtp.transport.smtp.protocol import SMTPClientProtocol
from garlicsmtp.transport.smtp.exceptions import SMTPClientError

class FakeSocketMultiReply:

    def __init__(self):
        self.sent = b""
        self.replies = [
            b"354 End data\r\n",
            b"250 Message accepted\r\n",
        ]

    def sendall(self, data):
        self.sent += data

    def recv(self, size):
        return self.replies.pop(0)

    def close(self):
        pass

class FakeSocketQuit:

    def __init__(self):
        self.sent = b""

    def sendall(self, data):
        self.sent += data

    def recv(self, size):
        return b"221 Bye\r\n"

    def close(self):
        pass

class FakeSocket:

    def __init__(self):

        self.sent = b""

    def sendall(self, data):

        self.sent += data

    def recv(self, size):

        return b"250 OK\r\n"

    def close(self):

        pass


def test_protocol_send():

    connection = SMTPConnection()
    
    connection.socket = FakeSocket()

    connection._buffer = b""

    protocol = SMTPClientProtocol(connection)

    protocol.send_command("EHLO garlic")

    assert connection.socket.sent == b"EHLO garlic\r\n"


def test_protocol_receive():

    connection = SMTPConnection()
    
    connection.socket = FakeSocket()

    connection._buffer = b""

    protocol = SMTPClientProtocol(connection)

    reply = protocol.read_reply()

    assert reply.code == 250
    assert reply.message == "OK"

def test_protocol_ehlo():

    connection = SMTPConnection()
    
    connection.socket = FakeSocket()

    connection._buffer = b""

    protocol = SMTPClientProtocol(connection)

    reply = protocol.ehlo("garlic.onion")

    assert connection.socket.sent == (
        b"EHLO garlic.onion\r\n"
    )

    assert reply.code == 250

class FakeSocketE2EECapability:

    def __init__(self):
        self.sent = b""
        self.replies = [
            b"250-Hello garlic.onion\r\n",
            b"250-GARLICSMTP-E2EE v=1; alg=x25519; key=dGVzdA==\r\n",
            b"250 OK\r\n",
        ]

    def sendall(self, data):
        self.sent += data

    def recv(self, size):
        return self.replies.pop(0)

    def close(self):
        pass


def test_protocol_ehlo_reads_e2ee_capability():
    connection = SMTPConnection()

    connection.socket = FakeSocketE2EECapability()
    connection._buffer = b""

    protocol = SMTPClientProtocol(
        connection
    )

    reply = protocol.ehlo(
        "garlic.onion"
    )

    assert reply.code == 250
    assert reply.message == (
        "Hello garlic.onion\n"
        "GARLICSMTP-E2EE "
        "v=1; alg=x25519; key=dGVzdA==\n"
        "OK"
    )

def test_protocol_ehlo_exposes_e2ee_capability():
    connection = SMTPConnection()

    connection.socket = FakeSocketE2EECapability()
    connection._buffer = b""

    protocol = SMTPClientProtocol(
        connection
    )

    reply = protocol.ehlo(
        "garlic.onion"
    )

    assert reply.capability(
        "GARLICSMTP-E2EE"
    ) == (
        "v=1; alg=x25519; key=dGVzdA=="
    )

def test_protocol_ehlo_returns_none_for_missing_capability():
    connection = SMTPConnection()

    connection.socket = FakeSocket()
    connection._buffer = b""

    protocol = SMTPClientProtocol(
        connection
    )

    reply = protocol.ehlo(
        "garlic.onion"
    )

    assert reply.capability(
        "GARLICSMTP-E2EE"
    ) is None

def test_protocol_mail_from():

    connection = SMTPConnection()
    
    connection.socket = FakeSocket()

    connection._buffer = b""

    protocol = SMTPClientProtocol(connection)

    reply = protocol.mail_from("alice@example.com")

    assert connection.socket.sent == (
        b"MAIL FROM:<alice@example.com>\r\n"
    )

    assert reply.code == 250


def test_protocol_rcpt_to():

    connection = SMTPConnection()
    
    connection.socket = FakeSocket()

    connection._buffer = b""

    protocol = SMTPClientProtocol(connection)

    reply = protocol.rcpt_to("bob@example.com")

    assert connection.socket.sent == (
        b"RCPT TO:<bob@example.com>\r\n"
    )

    assert reply.code == 250


def test_protocol_data():

    connection = SMTPConnection()
    
    connection.socket = FakeSocketMultiReply()

    connection._buffer = b""

    protocol = SMTPClientProtocol(connection)

    reply = protocol.data("Subject: Test\r\n\r\nHello")

    assert connection.socket.sent == (
        b"DATA\r\n"
        b"Subject: Test\r\n\r\nHello\r\n.\r\n"
    )

    assert reply.code == 250


def test_protocol_quit():

    connection = SMTPConnection()
    
    connection.socket = FakeSocketQuit()

    connection._buffer = b""

    protocol = SMTPClientProtocol(connection)

    reply = protocol.quit()

    assert connection.socket.sent == b"QUIT\r\n"
    assert reply.code == 221


def test_protocol_data_dot_stuffs_leading_dots():
    connection = SMTPConnection()

    connection.socket = FakeSocketMultiReply()
    connection._buffer = b""

    protocol = SMTPClientProtocol(
        connection
    )

    reply = protocol.data(
        "line one\r\n"
        ".leading dot\r\n"
        "..two leading dots"
    )

    assert connection.socket.sent == (
        b"DATA\r\n"
        b"line one\r\n"
        b"..leading dot\r\n"
        b"...two leading dots\r\n"
        b".\r\n"
    )

    assert reply.code == 250


@pytest.mark.parametrize(
    "line_count, should_reject",
    [
        (255, False),
        (256, False),
        (257, True),
    ],
)
def test_protocol_enforces_reply_line_limit(
    line_count,
    should_reject,
):
    connection = SMTPConnection()

    fake_socket = FakeSocketMultiReply()

    fake_socket.replies = (
        [b"250-Continuation\r\n"] * (line_count - 1)
        + [b"250 OK\r\n"]
    )

    connection.socket = fake_socket
    connection._buffer = b""

    protocol = SMTPClientProtocol(connection)

    if should_reject:
        with pytest.raises(SMTPClientError):
            protocol.read_reply()
    else:
        reply = protocol.read_reply()

        assert reply.code == 250
        assert len(reply.message.splitlines()) == line_count


@pytest.mark.parametrize(
    "reply_size, should_reject",
    [
        (524287, False),
        (524288, False),
        (524289, True),
    ],
)
def test_protocol_enforces_reply_byte_limit(
    reply_size,
    should_reject,
):
    connection = SMTPConnection()
    fake_socket = FakeSocketMultiReply()

    continuation = b"250-" + b"A" * 32764
    final_line = b"250 OK"

    remaining = (
        reply_size
        - 15 * len(continuation)
        - len(final_line)
    )

    last_continuation = (
        b"250-" + b"B" * (remaining - 4)
    )

    lines = (
        [continuation] * 15
        + [last_continuation, final_line]
    )

    assert sum(len(line) for line in lines) == reply_size

    payload = b"\r\n".join(lines) + b"\r\n"

    fake_socket.replies = [
        payload[offset:offset + 4096]
        for offset in range(0, len(payload), 4096)
    ]

    connection.socket = fake_socket
    connection._buffer = b""

    protocol = SMTPClientProtocol(connection)

    if should_reject:
        with pytest.raises(SMTPClientError):
            protocol.read_reply()
    else:
        reply = protocol.read_reply()

        assert reply.code == 250
        assert len(reply.message.splitlines()) == 17