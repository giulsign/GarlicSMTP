# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.transport.smtp.connection import SMTPConnection


class FakeSocket:

    def __init__(self):
        self.sent = b""

    def sendall(self, data):
        self.sent += data

    def recv(self, size):
        return b"220 smtp.example.com\r\n"

    def close(self):
        pass


def test_connection_send_receive():

    conn = SMTPConnection()

    conn.socket = FakeSocket()

    conn.send("EHLO test\r\n")

    assert conn.socket.sent == b"EHLO test\r\n"

    assert conn.receive() == "220 smtp.example.com\r\n"