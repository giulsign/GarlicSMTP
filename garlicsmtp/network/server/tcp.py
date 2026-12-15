# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import socket


class TCPServer:
    def __init__(self, host: str, port: int, backlog: int = 5):
        self.host = host
        self.port = port
        self.backlog = backlog
        self.socket: socket.socket | None = None

    def start(self) -> None:
        if self.socket is not None:
            raise RuntimeError("TCP server is already started")

        self.socket = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM,
        )

        try:
            self.socket.setsockopt(
                socket.SOL_SOCKET,
                socket.SO_REUSEADDR,
                1,
            )
            self.socket.bind((self.host, self.port))
            self.socket.listen(self.backlog)
        except Exception:
            self.stop()
            raise

    def accept(self):
        if self.socket is None:
            raise RuntimeError("TCP server is not started")

        return self.socket.accept()

    def stop(self) -> None:
        if self.socket is not None:
            self.socket.close()
            self.socket = None

    def accept_once(self):
        if self.socket is None:
            raise RuntimeError("TCP server is not started")

        self.socket.settimeout(0.1)

        try:
            return self.socket.accept()
        except socket.timeout:
            return None