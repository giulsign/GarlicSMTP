# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import pytest

from garlicsmtp.network.socks5.exceptions import Socks5HandshakeError

from garlicsmtp.network.socks5.connection import Socks5Connection


class FakeSocket:

    def __init__(self):
        self.sent = b""
        self.closed = False

    def sendall(self, data):
        self.sent += data

    def recv(self, size):
        return b"OK"

    def close(self):
        self.closed = True


def test_socks5_connection_send_receive_close():

    conn = Socks5Connection()
    conn.socket = FakeSocket()

    conn.send(b"HELLO")

    assert conn.socket.sent == b"HELLO"

    assert conn.receive() == b"OK"

    sock = conn.socket

    conn.close()

    assert sock.closed is True
    assert conn.socket is None


def test_socks5_handshake():

    conn = Socks5Connection()
    conn.socket = FakeSocket()
    conn.socket.response = b"\x05\x00"

    def recv(size):
        return conn.socket.response

    conn.socket.recv = recv

    conn.handshake()

    assert conn.socket.sent == b"\x05\x01\x00"





def test_socks5_handshake_failure():

    conn = Socks5Connection()
    conn.socket = FakeSocket()
    conn.socket.response = b"\x05\xff"

    def recv(size):
        return conn.socket.response

    conn.socket.recv = recv

    with pytest.raises(Socks5HandshakeError):
        conn.handshake()


def test_socks5_connection_closes_previous_socket_on_reconnect(
    monkeypatch,
):
    first_socket = FakeSocket()
    second_socket = FakeSocket()
    sockets = iter([first_socket, second_socket])

    monkeypatch.setattr(
        "garlicsmtp.network.socks5.connection.socket.create_connection",
        lambda *args, **kwargs: next(sockets),
    )

    conn = Socks5Connection()

    conn.connect()
    assert conn.socket is first_socket

    conn.connect()

    assert first_socket.closed is True
    assert conn.socket is second_socket

    conn.close()
    assert second_socket.closed is True
    assert conn.socket is None


@pytest.mark.parametrize(
    "host",
    [
        "localhost",
        "proxy.example.invalid",
        "0.0.0.0",
        "192.168.1.10",
        "10.0.0.1",
        "8.8.8.8",
        "::",
        "2001:db8::1",
        "",
    ],
)
def test_socks5_connection_rejects_non_loopback_hosts(
    host,
    monkeypatch,
):
    def unexpected_connection(*args, **kwargs):
        pytest.fail(
            "Socket creation must not be attempted"
        )

    monkeypatch.setattr(
        "garlicsmtp.network.socks5.connection.socket.create_connection",
        unexpected_connection,
    )

    with pytest.raises(
        ValueError,
        match="loopback",
    ):
        Socks5Connection(
            proxy_host=host,
        )


@pytest.mark.parametrize(
    "host",
    [
        "127.0.0.1",
        "127.0.0.2",
        "127.0.0.4",
        "127.255.255.254",
        "::1",
        "0:0:0:0:0:0:0:1",
    ],
)
def test_socks5_connection_accepts_loopback_hosts(host):
    conn = Socks5Connection(
        proxy_host=host,
        proxy_port=9150,
    )

    assert conn.proxy_host == host
    assert conn.proxy_port == 9150
    assert conn.socket is None


@pytest.mark.parametrize(
    "host",
    [
        None,
        True,
        2130706433,
        b"127.0.0.1",
    ],
)
def test_socks5_connection_rejects_non_string_hosts(host):
    with pytest.raises(
        ValueError,
        match="loopback",
    ):
        Socks5Connection(
            proxy_host=host,
        )


@pytest.mark.parametrize(
    "port",
    [
        0,
        -1,
        65536,
        100000,
    ],
)
def test_socks5_connection_rejects_out_of_range_ports(port):
    with pytest.raises(
        ValueError,
        match="port",
    ):
        Socks5Connection(
            proxy_port=port,
        )


@pytest.mark.parametrize(
    "port",
    [
        True,
        False,
        None,
        "9050",
        9050.0,
        b"9050",
    ],
)
def test_socks5_connection_rejects_non_integer_ports(port):
    with pytest.raises(
        TypeError,
        match="port",
    ):
        Socks5Connection(
            proxy_port=port,
        )


@pytest.mark.parametrize(
    "attribute, value, expected_error",
    [
        ("proxy_host", "localhost", ValueError),
        ("proxy_host", "192.168.1.10", ValueError),
        ("proxy_host", "8.8.8.8", ValueError),
        ("proxy_host", "2001:db8::1", ValueError),
        ("proxy_host", None, ValueError),
        ("proxy_port", 0, ValueError),
        ("proxy_port", 65536, ValueError),
        ("proxy_port", True, TypeError),
        ("proxy_port", "9050", TypeError),
    ],
)
def test_socks5_connection_revalidates_endpoint_before_connect(
    attribute,
    value,
    expected_error,
    monkeypatch,
):
    conn = Socks5Connection()

    setattr(conn, attribute, value)

    def unexpected_connection(*args, **kwargs):
        pytest.fail(
            "Socket creation must not be attempted "
            "with an invalid proxy endpoint"
        )

    monkeypatch.setattr(
        "garlicsmtp.network.socks5.connection.socket.create_connection",
        unexpected_connection,
    )

    with pytest.raises(expected_error):
        conn.connect()

    assert conn.socket is None


@pytest.mark.parametrize(
    "host, port",
    [
        ("127.0.0.1", 9050),
        ("127.0.0.2", 9150),
        ("127.0.0.4", 1),
        ("127.255.255.254", 65535),
        ("::1", 9050),
        ("0:0:0:0:0:0:0:1", 9150),
    ],
)
def test_socks5_connection_uses_validated_endpoint(
    host,
    port,
    monkeypatch,
):
    calls = []
    fake_socket = FakeSocket()

    def create_connection(address, timeout):
        calls.append((address, timeout))
        return fake_socket

    monkeypatch.setattr(
        "garlicsmtp.network.socks5.connection.socket.create_connection",
        create_connection,
    )

    conn = Socks5Connection(
        proxy_host=host,
        proxy_port=port,
    )

    conn.connect()

    assert calls == [
        ((host, port), conn.timeout),
    ]
    assert conn.socket is fake_socket

    conn.close()

    assert fake_socket.closed is True
    assert conn.socket is None