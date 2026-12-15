# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import pytest
from garlicsmtp.queue.factory import QueueFactory
from garlicsmtp.transport.onion.transport import OnionTransport
from garlicsmtp.exceptions import PermanentDeliveryError
from garlicsmtp.security.encryption_capability import (
    EncryptionCapability,
)
from garlicsmtp.exceptions import (
    TemporaryDeliveryError,
)
from garlicsmtp.security.encryption_key_store import (
    MemoryEncryptionKeyStore,
)
from garlicsmtp.queue.manager import QueueManager
from garlicsmtp.queue.worker import QueueWorker
from garlicsmtp.transport.manager import TransportManager


class FakeConnection:

    def __init__(self):
        self.socket = object()
        self.closed = False

    def close(self):
        self.closed = True


class FakeSocksClient:

    def __init__(self):
        self.connected = []
        self.connection = FakeConnection()

    def connect(
        self,
        host,
        port,
    ):
        self.connected.append(
            (host, port)
        )

        return self.connection

class FakeSMTPClient:

    def __init__(
        self,
        e2ee_capability=(
            "v=1; alg=x25519; "
            "key=CQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="
        ),
    ):
        self.delivered = []
        self.e2ee_capability = (
            e2ee_capability
        )

    def discover_e2ee_capability(self):
        return self.e2ee_capability

    def deliver(self, message):
        self.delivered.append(
            message
        )

        return True

    

def test_onion_transport_connects_and_delivers(message):

    host = "a" * 56 + ".onion"

    message.envelope.recipients = [
        f"bob@{host}"
    ]

    item = QueueFactory.create(
        message
    )

    socks = FakeSocksClient()
    smtp = FakeSMTPClient()

    transport = OnionTransport(
        socks_client=socks,
        smtp_client_factory=(
            lambda connection: smtp
        ),
    )

    assert transport.deliver(item) is True

    assert socks.connected == [
        (host, 25)
    ]

    assert smtp.delivered == [
        message
    ]

    assert socks.connection.closed is True

def test_onion_transport_reports_discovered_e2ee_capability(
    message,
):
    host = "a" * 56 + ".onion"

    message.envelope.recipients = [
        f"bob@{host}"
    ]

    item = QueueFactory.create(
        message
    )

    socks = FakeSocksClient()
    smtp = FakeSMTPClient()

    discovered = []

    transport = OnionTransport(
        socks_client=socks,
        smtp_client_factory=(
            lambda connection: smtp
        ),
        e2ee_capability_callback=(
            lambda hostname, capability:
            discovered.append(
                (hostname, capability)
            )
        ),
    )

    assert transport.deliver(item) is True

    assert len(discovered) == 1

    discovered_host, capability = (
        discovered[0]
    )

    assert discovered_host == host

    assert isinstance(
        capability,
        EncryptionCapability,
    )

    assert capability.serialize() == (
        "v=1; alg=x25519; "
        "key=CQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="
    )

class ScriptedSocket:

    def __init__(self):
        self.sent = bytearray()
        self.closed = False
        self.timeout = None

        self.responses = bytearray(
            b"220 mail.hidden ready\r\n"
            b"250 mail.hidden\r\n"
            b"250 sender accepted\r\n"
            b"250 recipient accepted\r\n"
            b"250 recipient accepted\r\n"
            b"354 end with dot\r\n"
            b"250 message accepted\r\n"
            b"221 bye\r\n"
        )

    def settimeout(self, timeout):
        self.timeout = timeout

    def sendall(self, data):
        self.sent.extend(data)

    def recv(self, size):
        if not self.responses:
            return b""

        data = bytes(
            self.responses[:size]
        )

        del self.responses[:size]

        return data

    def close(self):
        self.closed = True


class ScriptedSocksConnection:

    def __init__(self):
        self.socket = ScriptedSocket()
        self.closed = False

    def close(self):
        self.socket.close()
        self.closed = True


class ScriptedSocksClient:

    def __init__(self):
        self.connection = ScriptedSocksConnection()
        self.connected = []

    def connect(self, host, port):
        self.connected.append(
            (host, port)
        )

        return self.connection
    

def test_onion_transport_runs_real_smtp_client(message):

    host = "a" * 56 + ".onion"

    message.envelope.sender = (
        "alice@sender.onion"
    )

    message.envelope.recipients = [
        f"bob@{host}",
        f"carol@{host}",
    ]

    message.headers.fields[
        "Subject"
    ] = "Tor delivery test"

    message.body = "Hello over Tor"

    item = QueueFactory.create(
        message
    )

    socks = ScriptedSocksClient()

    transport = OnionTransport(
        socks_client=socks,
    )

    assert transport.deliver(item) is True

    assert socks.connected == [
        (host, 25)
    ]

    sent = bytes(
        socks.connection.socket.sent
    ).decode("utf-8")

    assert sent == (
        "EHLO [127.0.0.1]\r\n"
        "MAIL FROM:<alice@sender.onion>\r\n"
        f"RCPT TO:<bob@{host}>\r\n"
        f"RCPT TO:<carol@{host}>\r\n"
        "DATA\r\n"
        "Subject: Tor delivery test\r\n"
        "\r\n"
        "Hello over Tor\r\n"
        ".\r\n"
        "QUIT\r\n"
    )

    assert socks.connection.closed is True


import pytest

from garlicsmtp.exceptions import PermanentDeliveryError


def test_onion_transport_rejects_recipients_on_different_hosts(
    message,
):
    first_host = "a" * 56 + ".onion"
    second_host = "b" * 56 + ".onion"

    message.envelope.recipients = [
        f"bob@{first_host}",
        f"carol@{second_host}",
    ]

    item = QueueFactory.create(
        message
    )

    socks = FakeSocksClient()
    smtp = FakeSMTPClient()

    transport = OnionTransport(
        socks_client=socks,
        smtp_client_factory=(
            lambda connection: smtp
        ),
    )

    with pytest.raises(
        PermanentDeliveryError,
        match="different onion hosts",
    ):
        transport.deliver(item)

    assert socks.connected == []
    assert smtp.delivered == []


def test_onion_transport_does_not_report_missing_e2ee_capability(
    message,
):
    host = "a" * 56 + ".onion"

    message.envelope.recipients = [
        f"bob@{host}"
    ]

    item = QueueFactory.create(
        message
    )

    socks = FakeSocksClient()

    smtp = FakeSMTPClient(
        e2ee_capability=None,
    )

    discovered = []

    transport = OnionTransport(
        socks_client=socks,
        smtp_client_factory=(
            lambda connection: smtp
        ),
        e2ee_capability_callback=(
            lambda hostname, capability:
            discovered.append(
                (hostname, capability)
            )
        ),
    )

    assert transport.deliver(item) is True

    assert discovered == []


def test_onion_transport_reports_parsed_e2ee_capability(
    message,
):
    host = "a" * 56 + ".onion"

    message.envelope.recipients = [
        f"bob@{host}"
    ]

    item = QueueFactory.create(
        message
    )

    socks = FakeSocksClient()
    smtp = FakeSMTPClient()

    discovered = []

    transport = OnionTransport(
        socks_client=socks,
        smtp_client_factory=(
            lambda connection: smtp
        ),
        e2ee_capability_callback=(
            lambda hostname, capability:
            discovered.append(
                (hostname, capability)
            )
        ),
    )

    assert transport.deliver(item) is True

    assert len(discovered) == 1

    discovered_host, capability = (
        discovered[0]
    )

    assert discovered_host == host

    assert isinstance(
        capability,
        EncryptionCapability,
    )

    assert capability.serialize() == (
        "v=1; alg=x25519; "
        "key=CQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="
    )


def test_onion_transport_treats_invalid_e2ee_capability_as_temporary_error(
    message,
):
    host = "a" * 56 + ".onion"

    message.envelope.recipients = [
        f"bob@{host}"
    ]

    item = QueueFactory.create(
        message
    )

    socks = FakeSocksClient()

    smtp = FakeSMTPClient(
        e2ee_capability=(
            "v=1; alg=x25519; key=dGVzdA=="
        ),
    )

    transport = OnionTransport(
        socks_client=socks,
        smtp_client_factory=(
            lambda connection: smtp
        ),
    )

    with pytest.raises(
        TemporaryDeliveryError,
        match="Invalid E2EE capability",
    ):
        transport.deliver(item)


def test_onion_transport_discovered_key_can_be_pinned(
    message,
):
    host = "a" * 56 + ".onion"

    message.envelope.recipients = [
        f"bob@{host}"
    ]

    item = QueueFactory.create(
        message
    )

    socks = FakeSocksClient()
    smtp = FakeSMTPClient()

    store = MemoryEncryptionKeyStore()

    def remember_capability(
        hostname,
        capability,
    ):
        store.remember(
            hostname,
            capability.public_key.public_bytes_raw(),
        )

    transport = OnionTransport(
        socks_client=socks,
        smtp_client_factory=(
            lambda connection: smtp
        ),
        e2ee_capability_callback=(
            remember_capability
        ),
    )

    assert transport.deliver(item) is True

    assert store.get(host) == (
        b"\x09" + bytes(31)
    )


def test_onion_transport_treats_e2ee_key_change_as_temporary_error(
    message,
):
    host = "a" * 56 + ".onion"

    message.envelope.recipients = [
        f"bob@{host}"
    ]
    
    def reject_changed_key(
        hostname,
        capability,
    ):
        raise ValueError(
            "encryption key changed"
        )

    socks_client = FakeSocksClient()

    smtp_client = FakeSMTPClient(
        e2ee_capability=(
            "v=1; alg=x25519; "
            "key=CQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="
        )
    )

    transport = OnionTransport(
        socks_client=socks_client,
        smtp_client_factory=lambda connection: smtp_client,
        e2ee_capability_callback=reject_changed_key,
    )

    item = QueueFactory.create(
        message
    )

    with pytest.raises(
        TemporaryDeliveryError,
        match="E2EE key rejected",
    ):
        transport.deliver(item)

    assert socks_client.connection.closed is True


def test_onion_transport_discovers_e2ee_before_delivering(
    message,
):
    host = "a" * 56 + ".onion"

    message.envelope.recipients = [
        f"bob@{host}"
    ]

    item = QueueFactory.create(
        message
    )

    socks = FakeSocksClient()
    events = []

    class DiscoverySMTPClient:

        e2ee_capability = None

        def discover_e2ee_capability(self):
            events.append("discover")

            self.e2ee_capability = (
                "v=1; alg=x25519; "
                "key=CQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="
            )

            return self.e2ee_capability

        def deliver(self, message):
            events.append("deliver")
            return True

    smtp = DiscoverySMTPClient()

    transport = OnionTransport(
        socks_client=socks,
        smtp_client_factory=(
            lambda connection: smtp
        ),
    )

    assert transport.deliver(item) is True

    assert events == [
        "discover",
        "deliver",
    ]


def test_onion_transport_rejects_changed_key_before_smtp_envelope(
    message,
):
    host = "a" * 56 + ".onion"

    message.envelope.sender = (
        "alice@sender.onion"
    )

    message.envelope.recipients = [
        f"bob@{host}"
    ]

    message.body = "must not be sent"

    item = QueueFactory.create(
        message
    )

    socks = ScriptedSocksClient()

    socks.connection.socket.responses = bytearray(
        (
            "220 mail.hidden ready\r\n"
            "250-mail.hidden\r\n"
            "250 GARLICSMTP-E2EE "
            "v=1; alg=x25519; "
            "key=CQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=\r\n"
        ).encode("ascii")
    )

    def reject_changed_key(
        hostname,
        capability,
    ):
        raise ValueError(
            "encryption key changed"
        )

    transport = OnionTransport(
        socks_client=socks,
        e2ee_capability_callback=(
            reject_changed_key
        ),
    )

    with pytest.raises(
        TemporaryDeliveryError,
        match="E2EE key rejected",
    ):
        transport.deliver(item)

    sent = bytes(
        socks.connection.socket.sent
    ).decode("utf-8")

    assert sent == (
        "EHLO [127.0.0.1]\r\n"
    )

    assert "MAIL FROM:" not in sent
    assert "RCPT TO:" not in sent
    assert "DATA\r\n" not in sent
    assert "must not be sent" not in sent

    assert (
        socks.connection.closed
        is True
    )


def test_onion_transport_can_discover_e2ee_without_delivering(
    message,
):
    host = "a" * 56 + ".onion"

    message.envelope.recipients = [
        f"bob@{host}"
    ]

    socks = FakeSocksClient()
    smtp = FakeSMTPClient()

    discovered = []

    transport = OnionTransport(
        socks_client=socks,
        smtp_client_factory=(
            lambda connection: smtp
        ),
        e2ee_capability_callback=(
            lambda hostname, capability:
            discovered.append(
                (hostname, capability)
            )
        ),
    )

    capability = (
        transport.discover_e2ee_capability(
            host
        )
    )

    assert isinstance(
        capability,
        EncryptionCapability,
    )

    assert capability.serialize() == (
        "v=1; alg=x25519; "
        "key=CQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="
    )

    assert len(discovered) == 1

    discovered_host, discovered_capability = (
        discovered[0]
    )

    assert discovered_host == host

    assert (
        discovered_capability.serialize()
        == capability.serialize()
    )

    assert smtp.delivered == []

    assert socks.connected == [
        (host, 25)
    ]

    assert socks.connection.closed is True


def test_onion_transport_deliver_uses_discovery_before_delivery(
    message,
):
    host = "a" * 56 + ".onion"

    message.envelope.recipients = [
        f"bob@{host}"
    ]

    events = []

    class OrderedSMTPClient(
        FakeSMTPClient
    ):
        def discover_e2ee_capability(self):
            events.append("discover")
            return super().discover_e2ee_capability()

        def deliver(self, message):
            events.append("deliver")
            return super().deliver(message)

    socks = FakeSocksClient()
    smtp = OrderedSMTPClient()

    transport = OnionTransport(
        socks_client=socks,
        smtp_client_factory=(
            lambda connection: smtp
        ),
    )

    assert transport.deliver(
        QueueFactory.create(message)
    ) is True

    assert events == [
        "discover",
        "deliver",
    ]


@pytest.mark.parametrize(
    "operation",
    ["deliver", "discover"],
)
def test_onion_transport_aborts_on_key_persistence_failure(
    message,
    tmp_path,
    monkeypatch,
    operation,
):
    from garlicsmtp.security import encryption_key_store
    from garlicsmtp.security.encryption_key_store import (
        FileEncryptionKeyStore,
    )

    host = "a" * 56 + ".onion"

    message.envelope.recipients = [
        f"bob@{host}"
    ]

    path = tmp_path / "keys.json"
    store = FileEncryptionKeyStore(path)

    socks = FakeSocksClient()
    smtp = FakeSMTPClient()

    def fail_replace(*args, **kwargs):
        raise OSError(
            "simulated key persistence failure"
        )

    monkeypatch.setattr(
        encryption_key_store.os,
        "replace",
        fail_replace,
    )

    def remember_capability(hostname, capability):
        store.remember(
            hostname,
            capability.public_key.public_bytes_raw(),
        )

    transport = OnionTransport(
        socks_client=socks,
        smtp_client_factory=lambda connection: smtp,
        e2ee_capability_callback=remember_capability,
    )

    with pytest.raises(TemporaryDeliveryError):
        if operation == "deliver":
            transport.deliver(
                QueueFactory.create(message)
            )
        else:
            transport.discover_e2ee_capability(host)

    assert smtp.delivered == []
    assert socks.connection.closed is True
    assert store.get(host) is None
    assert not path.exists()
    assert list(tmp_path.iterdir()) == []


def test_onion_transport_preserves_ciphertext_without_capability(
    message,
    tmp_path,
):
    from cryptography.hazmat.primitives.asymmetric.x25519 import (
        X25519PrivateKey,
    )
    from garlicsmtp.security.encryption_key_store import (
        FileEncryptionKeyStore,
    )
    from garlicsmtp.security.encryptor import (
        ENCRYPTION_HEADER,
        MessageEncryptor,
    )
    from garlicsmtp.security.decryptor import (
        MessageDecryptor,
    )

    host = "a" * 56 + ".onion"

    message.envelope.recipients = [
        f"bob@{host}"
    ]

    message.body = "CONFIDENTIAL-DOWNGRADE-SENTINEL"

    private_key = X25519PrivateKey.generate()
    public_key = private_key.public_key()
    public_key_bytes = public_key.public_bytes_raw()

    path = tmp_path / "keys.json"
    store = FileEncryptionKeyStore(path)

    store.remember(
        host,
        public_key_bytes,
    )

    original_store = path.read_bytes()

    encrypted = MessageEncryptor().encrypt(
        message,
        public_key,
    )

    original_ciphertext = encrypted.body
    original_headers = encrypted.headers.fields.copy()

    socks = FakeSocksClient()

    smtp = FakeSMTPClient(
        e2ee_capability=None,
    )

    def remember_capability(hostname, capability):
        pytest.fail(
            "Missing capability must not update pinned key"
        )

    transport = OnionTransport(
        socks_client=socks,
        smtp_client_factory=lambda connection: smtp,
        e2ee_capability_callback=remember_capability,
    )

    assert transport.deliver(
        QueueFactory.create(encrypted)
    ) is True

    assert len(smtp.delivered) == 1

    delivered = smtp.delivered[0]

    assert delivered.body == original_ciphertext
    assert delivered.headers.fields == original_headers

    assert delivered.headers.get(
        ENCRYPTION_HEADER
    ) is not None

    assert message.body not in delivered.body

    assert store.get(host) == public_key_bytes
    assert path.read_bytes() == original_store

    assert FileEncryptionKeyStore(path).get(
        host
    ) == public_key_bytes

    decrypted = MessageDecryptor().decrypt(
        delivered,
        private_key,
    )

    assert decrypted.body == message.body
    assert decrypted.headers.fields == message.headers.fields

    assert socks.connection.closed is True


@pytest.mark.parametrize(
    "operation",
    ["discover", "deliver"],
)
@pytest.mark.parametrize(
    "invalid_public_key",
    [
        bytes(32),
        b"\x01" + bytes(31),
    ],
    ids=[
        "zero-coordinate",
        "one-coordinate",
    ],
)
def test_onion_transport_rejects_unusable_key_before_persistence(
    message,
    tmp_path,
    operation,
    invalid_public_key,
):
    import base64

    from cryptography.hazmat.primitives.asymmetric.x25519 import (
        X25519PrivateKey,
    )
    from garlicsmtp.security.encryption_key_store import (
        FileEncryptionKeyStore,
    )

    host = "a" * 56 + ".onion"

    message.envelope.recipients = [
        f"bob@{host}"
    ]

    path = tmp_path / "encryption-keys.json"
    store = FileEncryptionKeyStore(path)

    encoded_key = base64.b64encode(
        invalid_public_key
    ).decode("ascii")

    socks = FakeSocksClient()
    smtp = FakeSMTPClient(
        e2ee_capability=(
            "v=1; alg=x25519; "
            f"key={encoded_key}"
        )
    )

    def remember_capability(hostname, capability):
        store.remember(
            hostname,
            capability.public_key.public_bytes_raw(),
        )

    transport = OnionTransport(
        socks_client=socks,
        smtp_client_factory=lambda connection: smtp,
        e2ee_capability_callback=remember_capability,
    )

    with pytest.raises(
        TemporaryDeliveryError,
        match="Invalid E2EE capability",
    ):
        if operation == "discover":
            transport.discover_e2ee_capability(host)
        else:
            transport.deliver(
                QueueFactory.create(message)
            )

    assert store.get(host) is None
    assert not path.exists()
    assert list(tmp_path.iterdir()) == []
    assert smtp.delivered == []
    assert socks.connection.closed is True

    valid_public_key = (
        X25519PrivateKey.generate().public_key()
    )

    valid_key_bytes = (
        valid_public_key.public_bytes_raw()
    )

    valid_socks = FakeSocksClient()
    valid_smtp = FakeSMTPClient(
        e2ee_capability=EncryptionCapability(
            public_key=valid_public_key,
        ).serialize()
    )

    valid_transport = OnionTransport(
        socks_client=valid_socks,
        smtp_client_factory=lambda connection: valid_smtp,
        e2ee_capability_callback=remember_capability,
    )

    capability = (
        valid_transport.discover_e2ee_capability(host)
    )

    assert capability is not None
    assert store.get(host) == valid_key_bytes
    assert path.is_file()

    reloaded = FileEncryptionKeyStore(path)

    assert reloaded.get(host) == valid_key_bytes
    assert valid_smtp.delivered == []
    assert valid_socks.connection.closed is True


def test_onion_transport_enables_absolute_smtp_deadline(
    monkeypatch,
):
    monkeypatch.setattr(
        "garlicsmtp.network.text.connection.time.monotonic",
        lambda: 1000.0,
    )

    socks = ScriptedSocksClient()

    transport = OnionTransport(
        socks_client=socks,
    )

    smtp_client = transport.smtp_client_factory(
        socks.connection,
    )

    connection = smtp_client.connection

    assert connection.max_session_duration == 300.0
    assert connection._deadline == 1300.0
    assert connection.timeout == 30.0
    assert socks.connection.socket.timeout == 30.0


@pytest.mark.parametrize(
    "operation",
    ["deliver", "discover"],
)
def test_onion_transport_handles_expired_smtp_deadline(
    monkeypatch,
    message,
    operation,
):
    clock = [1000.0]

    monkeypatch.setattr(
        "garlicsmtp.network.text.connection.time.monotonic",
        lambda: clock[0],
    )

    host = "a" * 56 + ".onion"

    message.envelope.recipients = [
        f"bob@{host}"
    ]

    item = QueueFactory.create(message)

    socks = ScriptedSocksClient()
    socket = socks.connection.socket

    original_recv = socket.recv

    def delayed_recv(size):
        clock[0] += 300.0
        return original_recv(size)

    monkeypatch.setattr(
        socket,
        "recv",
        delayed_recv,
    )

    transport = OnionTransport(
        socks_client=socks,
    )

    with pytest.raises(
        TemporaryDeliveryError,
        match="session deadline exceeded",
    ) as exc_info:
        if operation == "deliver":
            transport.deliver(item)
        else:
            transport.discover_e2ee_capability(host)

    assert isinstance(
        exc_info.value.__cause__,
        TimeoutError,
    )

    assert socks.connection.closed is True
    assert socket.closed is True
    assert socket.sent == b""


@pytest.mark.parametrize(
    "quit_reply",
    [
        b"221 bye\r\n",
        b"500 QUIT failed\r\n",
        b"",
    ],
    ids=[
        "normal-quit",
        "rejected-quit",
        "disconnected-before-quit-reply",
    ],
)
def test_queue_worker_acknowledges_accepted_onion_delivery(
    message,
    quit_reply,
):
    host = "a" * 56 + ".onion"

    message.envelope.recipients = [
        f"bob@{host}",
        f"carol@{host}",
    ]

    item = QueueFactory.create(message)

    queue = QueueManager()
    queue.enqueue(item)

    socks = ScriptedSocksClient()

    socks.connection.socket.responses = bytearray(
        b"220 mail.hidden ready\r\n"
        b"250 mail.hidden\r\n"
        b"250 sender accepted\r\n"
        b"250 recipient accepted\r\n"
        b"250 recipient accepted\r\n"
        b"354 end with dot\r\n"
        b"250 message accepted\r\n"
        + quit_reply
    )

    transport = OnionTransport(
        socks_client=socks,
    )

    manager = TransportManager(
        default_transport=transport,
    )

    worker = QueueWorker(
        queue,
        manager,
    )

    assert queue.size() == 1

    assert worker.process() is True

    assert queue.size() == 0
    assert queue.peek() is None

    assert worker.process() is False

    assert socks.connected == [
        (host, 25),
    ]

    assert bytes(
        socks.connection.socket.sent
    ).endswith(
        b"\r\n.\r\nQUIT\r\n"
    )

    assert socks.connection.closed is True
    assert socks.connection.socket.closed is True