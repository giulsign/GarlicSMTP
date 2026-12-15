# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from socket import socket
import time


class SMTPConnection:
    """
    Wrapper di una connessione TCP.

    Non contiene logica SMTP.
    """

    BUFFER_SIZE = 4096
    MAX_LINE_SIZE = 64 * 1024

    def __init__(
        self,
        client: socket,
        address: tuple[str, int],
        deadline: float | None = None,
        idle_timeout: float | None = None,
    ):
        self.client = client
        self.address = address
        self._buffer = b""
        self.deadline = deadline
        self.idle_timeout = idle_timeout

    @property
    def ip(self) -> str:
        return self.address[0]

    @property
    def port(self) -> int:
        return self.address[1]

    def send(self, data: bytes):
        timeout = self.idle_timeout

        if self.deadline is not None:
            remaining = self.deadline - time.monotonic()

            if remaining <= 0:
                raise TimeoutError(
                    "SMTP session deadline exceeded"
                )

            timeout = (
                remaining
                if timeout is None
                else min(timeout, remaining)
            )

        if timeout is not None:
            self.client.settimeout(timeout)

        self.client.sendall(data)

    def receive(self) -> bytes:
        timeout = self.idle_timeout

        if self.deadline is not None:
            remaining = self.deadline - time.monotonic()

            if remaining <= 0:
                raise TimeoutError(
                    "SMTP session deadline exceeded"
                )

            timeout = (
                remaining
                if timeout is None
                else min(timeout, remaining)
            )

        if timeout is not None:
            self.client.settimeout(timeout)

        return self.client.recv(self.BUFFER_SIZE)

    def receive_line(self) -> str | None:
        if self.deadline is not None:
            if time.monotonic() >= self.deadline:
                raise TimeoutError(
                    "SMTP session deadline exceeded"
                )
            
        while b"\n" not in self._buffer:
            data = self.receive()

            if not data:
                if not self._buffer:
                    return None

                if len(self._buffer) > self.MAX_LINE_SIZE:
                    raise ValueError("SMTP line too long")

                line = self._buffer
                self._buffer = b""
                return line.decode("utf-8").rstrip("\r\n")

            self._buffer += data

            if b"\n" not in self._buffer:
                if len(self._buffer) > self.MAX_LINE_SIZE:
                    raise ValueError("SMTP line too long")

        line, self._buffer = self._buffer.split(b"\n", 1)

        if len(line) + 1 > self.MAX_LINE_SIZE:
            raise ValueError("SMTP line too long")

        return line.decode("utf-8").rstrip("\r\n")

    def close(self) -> None:
        self.client.close()