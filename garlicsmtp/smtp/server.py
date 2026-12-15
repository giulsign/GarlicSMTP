# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import threading
from socket import socket
import math
import time

from garlicsmtp.core.pipeline import Pipeline
from garlicsmtp.core.service import Service
from garlicsmtp.core.tickable import Tickable
from garlicsmtp.logger import Logger
from garlicsmtp.network.server import TCPServer
from garlicsmtp.smtp.connection import SMTPConnection
from garlicsmtp.smtp.protocol import SMTPProtocol
from garlicsmtp.security.verifier import MessageVerifier


class SMTPServer(Service, Tickable):

    def __init__(
        self,
        *,
        pipeline: Pipeline,
        host: str = "127.0.0.1",
        port: int = 2525,
        hostname: str = "localhost",
        logger=None,
        verifier: MessageVerifier | None = None,
        e2ee_capability: str | None = None,
        decryptor=None,
        encryption_private_key=None,
        address_policy=None,
        max_connections: int = 32,
        client_timeout: float = 30.0,
        session_timeout: float = 300.0,
    ):
        if not isinstance(max_connections, int) or isinstance(max_connections, bool) or max_connections < 1:
            raise ValueError("max_connections must be a positive integer")

        self.max_connections = max_connections
        if (
            isinstance(client_timeout, bool)
            or not isinstance(client_timeout, (int, float))
            or not math.isfinite(client_timeout)
            or client_timeout <= 0
        ):
            raise ValueError("client_timeout must be a positive finite number")

        self.client_timeout = float(client_timeout)
        if (
            isinstance(session_timeout, bool)
            or not isinstance(session_timeout, (int, float))
            or not math.isfinite(session_timeout)
            or session_timeout <= 0
        ):
            raise ValueError(
                "session_timeout must be a positive finite number"
            )

        self.session_timeout = float(session_timeout)
        self.server = TCPServer(
            host,
            port,
        )

        self.hostname = hostname
        self.running = False
        self.host = host
        self.port = port
        self.logger = logger or Logger()
        self.pipeline = pipeline
        self.verifier = verifier
        self.e2ee_capability = e2ee_capability
        self.decryptor = decryptor
        self.address_policy = address_policy
        self.encryption_private_key = (
            encryption_private_key
        )
        self._connection_threads = set()
        self._active_clients = set()
        self._threads_lock = threading.Lock()


    def start(self) -> None:
        self.server.start()

        self.logger.info(
            f"SMTP Server listening on "
            f"{self.host}:{self.port}"
        )

        self.running = True

    def stop(self) -> None:
        with self._threads_lock:
            self.running = False

        self.server.stop()

        with self._threads_lock:
            clients = list(
                self._active_clients
            )
            threads = list(
                self._connection_threads
            )

        for client in clients:
            try:
                client.shutdown(2)
            except (OSError, AttributeError):
                pass

            try:
                client.close()
            except Exception:
                pass

        for thread in threads:
            thread.join(
                timeout=2
            )

    def handle_connection(
        self,
        client: socket,
        address: tuple[str, int],
    ) -> None:
        client.settimeout(self.client_timeout)

        connection = SMTPConnection(
            client,
            address,
            deadline=time.monotonic() + self.session_timeout,
            idle_timeout=self.client_timeout,
        )

        protocol = SMTPProtocol(
            connection,
            hostname=self.hostname,
            pipeline=self.pipeline,
            verifier=self.verifier,
            e2ee_capability=self.e2ee_capability,
            decryptor=self.decryptor,
            encryption_private_key=(
                self.encryption_private_key
            ),
            address_policy=self.address_policy,
        )

        protocol.serve()

    def tick(self) -> None:
        if not self.running:
            return

        try:
            accepted = self.server.accept_once()

        except OSError:
            if not self.running:
                return

            raise

        if accepted is None:
            return

        client, address = accepted

        thread = threading.Thread(
            target=self._serve_connection,
            args=(
                client,
                address,
            ),
            daemon=True,
            name="smtp-connection",
        )

        start_error = None

        with self._threads_lock:
            if (
                not self.running
                or len(self._connection_threads) >= self.max_connections
            ):
                should_start = False
            else:
                should_start = True
                self._connection_threads.add(thread)
                self._active_clients.add(client)
                try:
                    thread.start()
                except Exception as exc:
                    self._connection_threads.discard(thread)
                    self._active_clients.discard(client)
                    start_error = exc

        if not should_start or start_error is not None:
            try:
                client.close()
            except Exception:
                pass

        if start_error is not None:
            raise start_error

    def _serve_connection(
        self,
        client,
        address,
    ) -> None:
        current = threading.current_thread()

        try:
            self.handle_connection(
                client,
                address,
            )

        except Exception as exc:
            self.logger.error(
                "SMTP connection error "
                f"[{type(exc).__name__}]"
            )

        finally:
            try:
                client.close()
            except Exception:
                pass

            with self._threads_lock:
                self._connection_threads.discard(
                    current
                )
                self._active_clients.discard(
                    client
                )

    @property
    def active_connections(self) -> int:
        with self._threads_lock:
            return len(
                self._connection_threads
            )