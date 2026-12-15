# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import socket
import time


class TextConnection:
    MAX_LINE_SIZE = 64 * 1024

    def __init__(
        self,
        timeout: float = 30.0,
        connected_socket: socket.socket | None = None,
        max_session_duration: float | None = None,
    ):
        self.timeout = timeout
        self.socket = connected_socket
        self._buffer = b""
        self.max_session_duration = max_session_duration
        self._deadline = None

        if self.socket is not None:
            self._start_session_deadline()
            self.socket.settimeout(timeout)

    def _start_session_deadline(self) -> None:
        self._deadline = (
            time.monotonic() + self.max_session_duration
            if self.max_session_duration is not None
            else None
        )

    def _check_session_deadline(self) -> None:
        if (
            self._deadline is not None
            and time.monotonic() >= self._deadline
        ):
            raise TimeoutError("session deadline exceeded")

    def _prepare_socket_operation(self) -> None:
        if self._deadline is None:
            return

        remaining = self._deadline - time.monotonic()

        if remaining <= 0:
            raise TimeoutError("session deadline exceeded")

        self.socket.settimeout(
            min(self.timeout, remaining)
        )

    def connect(
        self,
        host: str,
        port: int = 25,
    ) -> None:
        self.close()

        self.socket = socket.create_connection(
            (host, port),
            timeout=self.timeout,
        )

        self._start_session_deadline()

    def send(
        self,
        text: str,
    ) -> None:
        if self.socket is None:
            raise RuntimeError(
                "Text connection is not open"
            )

        self._check_session_deadline()
        self._prepare_socket_operation()

        self.socket.sendall(
            text.encode("utf-8")
        )

        self._check_session_deadline()



    def send_bytes(
        self,
        data: bytes,
    ) -> None:
        if self.socket is None:
            raise RuntimeError(
                "Text connection is not open"
            )
        self._check_session_deadline()
        self._prepare_socket_operation()
        self.socket.sendall(data)
        self._check_session_deadline()


    def receive(self) -> str:
        if self.socket is None:
            raise RuntimeError("Text connection is not open")
        self._check_session_deadline()
        self._prepare_socket_operation()
        data = self.socket.recv(4096)
        self._check_session_deadline()

        return data.decode("utf-8")

    def receive_line(self) -> str | None:
        if self.socket is None:
            raise RuntimeError("Text connection is not open")
        self._check_session_deadline()
        while b"\n" not in self._buffer:
            if len(self._buffer) >= self.MAX_LINE_SIZE:
                raise ValueError("IMAP line too long")
            self._prepare_socket_operation()
            chunk = self.socket.recv(4096)
            self._check_session_deadline()

            if not chunk:
                if not self._buffer:
                    return None

                if len(self._buffer) > self.MAX_LINE_SIZE:
                    raise ValueError("IMAP line too long")

                line = self._buffer
                self._buffer = b""
                return line.decode("utf-8").rstrip("\r\n")

            self._buffer += chunk

        line, self._buffer = self._buffer.split(b"\n", 1)

        if len(line) + 1 > self.MAX_LINE_SIZE:
            raise ValueError("IMAP line too long")

        return line.decode("utf-8").rstrip("\r")



    def receive_bytes(
        self,
        size: int,
    ) -> bytes | None:
        if size < 0:
            raise ValueError(
                "size must not be negative"
            )

        if self.socket is None:
            raise RuntimeError(
                "Connection is not open"
            )
        self._check_session_deadline()
        if size == 0:
            return b""
        while len(self._buffer) < size:
            self._prepare_socket_operation()

            chunk = self.socket.recv(
                min(4096, size - len(self._buffer))
            )

            self._check_session_deadline()

            if not chunk:
                return None

            self._buffer += chunk

        result = self._buffer[:size]

        self._buffer = self._buffer[
            size:
        ]

        return result

    def close(self) -> None:
        if self.socket is not None:
            self.socket.close()
            self.socket = None

        self._buffer = b""
        self._deadline = None