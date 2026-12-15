# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import ipaddress
import socket

from garlicsmtp.network.socks5.exceptions import Socks5ConnectionError
from garlicsmtp.network.socks5.exceptions import Socks5HandshakeError


class Socks5Connection:

    def __init__(
        self,
        proxy_host: str = "127.0.0.1",
        proxy_port: int = 9050,
        timeout: float = 30.0,
    ):
        self._validate_proxy_host(proxy_host)
        self._validate_proxy_port(proxy_port)

        self.proxy_host = proxy_host
        self.proxy_port = proxy_port
        self.timeout = timeout
        self.socket = None

    @staticmethod
    def _validate_proxy_host(host: str) -> None:
        if not isinstance(host, str):
            raise ValueError(
                "SOCKS5 proxy host must be "
                "an explicit loopback IP address"
            )

        try:
            address = ipaddress.ip_address(host)
        except ValueError as exc:
            raise ValueError(
                "SOCKS5 proxy host must be "
                "an explicit loopback IP address"
            ) from exc

        if not address.is_loopback:
            raise ValueError(
                "SOCKS5 proxy endpoint must "
                "use a loopback address"
            )

    @staticmethod
    def _validate_proxy_port(port: int) -> None:
        if not isinstance(port, int) or isinstance(port, bool):
            raise TypeError(
                "SOCKS5 proxy port must be an integer"
            )

        if not 1 <= port <= 65535:
            raise ValueError(
                "SOCKS5 proxy port must be "
                "between 1 and 65535"
            )

    def connect(self) -> None:
        self.close()
        proxy_host = self.proxy_host
        proxy_port = self.proxy_port

        self._validate_proxy_host(proxy_host)
        self._validate_proxy_port(proxy_port)

        try:
            self.socket = socket.create_connection(
                (proxy_host, proxy_port),
                timeout=self.timeout,
            )
        except OSError as exc:
            raise Socks5ConnectionError(
                f"Unable to connect to SOCKS5 proxy "
                f"{self.proxy_host}:{self.proxy_port}"
            ) from exc

    def send(self, data: bytes) -> None:
        self.socket.sendall(data)

    def receive(self, size: int = 4096) -> bytes:
        return self.socket.recv(size)

    def close(self) -> None:
        if self.socket is not None:
            self.socket.close()
            self.socket = None

    def handshake(self) -> None:
        self.send(
            b"\x05\x01\x00"
        )

        response = self.receive(2)

        if response != b"\x05\x00":
            raise Socks5HandshakeError(
                "SOCKS5 proxy rejected no-authentication method"
            )


    def receive_exactly(self, size: int) -> bytes:
        if self.socket is None:
            raise Socks5ConnectionError(
                "SOCKS5 connection is not open"
            )

        data = bytearray()

        while len(data) < size:
            chunk = self.socket.recv(
                size - len(data)
            )

            if not chunk:
                raise Socks5ConnectionError(
                    "SOCKS5 proxy closed the connection"
                )

            data.extend(chunk)

        return bytes(data)