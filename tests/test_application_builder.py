# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import pytest
from pathlib import Path

from garlicsmtp.application import (
    ApplicationBuilder,
)
from garlicsmtp.application.address_policy import (
    AddressPolicy,
)
from garlicsmtp.configuration import (
    ApplicationPaths,
    ApplicationSettings,
)
from garlicsmtp.tor.onion_service_manager import (
    OnionServiceManager,
)
from garlicsmtp.security.trust_store import (
    FileTrustStore,
)
from garlicsmtp.security.verifier import (
    Ed25519MessageVerifier,
)
from cryptography.hazmat.primitives import (
    serialization,
)
from garlicsmtp.security.encryption_capability import (
    EncryptionCapability,
)
from garlicsmtp.security.encryption_identity import (
    EncryptionIdentity,
)
from garlicsmtp.security.encryption_key_store import (
    FileEncryptionKeyStore,
)
from cryptography.hazmat.primitives.asymmetric.x25519 import (
    X25519PrivateKey,
)

from garlicsmtp.core.pipeline import (
    PipelineContext,
)

from garlicsmtp.security.decryptor import (
    MessageDecryptor,
)

from garlicsmtp.security.encryptor import (
    ENCRYPTION_HEADER,
)
from garlicsmtp.transport.onion.transport import (
    OnionTransport,
)
import sqlite3

from garlicsmtp.security.encryption_capability import (
    EncryptionCapability,
)
from garlicsmtp.security.decryptor import (
    MessageDecryptor,
)
from garlicsmtp.security.encryptor import (
    ENCRYPTION_HEADER,
)
from garlicsmtp.models import (
    Envelope,
    MailHeaders,
    MailMessage,
)
from garlicsmtp.security.encryptor import (
    MessageEncryptor,
)
from garlicsmtp.transport.smtp.client import (
    SMTPClient,
)
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
)

from garlicsmtp.security.signer import (
    MessageSigner,
)

from garlicsmtp.storage.entry import (
    VerificationStatus,
)
from garlicsmtp.security.auth import MemoryAuthenticator
from garlicsmtp.security.auth.persistent_imap_authenticator import (
    PersistentImapAuthenticator,
)
import garlicsmtp.application.builder as builder_module
from garlicsmtp.smtp.mime import (
    MimeAttachment,
)
from garlicsmtp.application.attachment_limit_admin import (
    AttachmentLimitAdminStore,
)
from garlicsmtp.security.encrypted_sqlite import (
    connect_encrypted_sqlite,
)
from garlicsmtp.application.onion_presence_http_service import (
    OnionPresenceHttpService,
)
from garlicsmtp.smtp.parser import SMTPParser
from garlicsmtp.smtp.session import SMTPSession


def test_application_builder_creates_context(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path / "garlicsmtp"
    )

    settings = ApplicationSettings()

    context = ApplicationBuilder(
        paths=paths,
        settings=settings,
        dek=dek,
    ).build()

    assert context.paths is paths
    assert context.settings is settings

    assert (
        context.paths.mailbox_database.exists()
    )

    assert (
        context.paths.queue_database.exists()
    )

    assert context.store is not None
    assert (
        context.store.attachment_store
        is not None
    )

    assert (
        context.store.attachment_store.path
        == paths.attachments_dir
    )
    assert context.queue is not None
    assert context.transport is not None
    assert context.pipeline is not None


def test_application_builder_creates_independent_address_policies(
    tmp_path,
    dek,
):
    first = ApplicationBuilder(
        paths=ApplicationPaths(
            root_dir=tmp_path / "first"
        ),
        settings=ApplicationSettings(),
        dek=dek,
    ).build()

    second = ApplicationBuilder(
        paths=ApplicationPaths(
            root_dir=tmp_path / "second"
        ),
        settings=ApplicationSettings(),
        dek=dek,
    ).build()

    assert isinstance(
        first.address_policy,
        AddressPolicy,
    )
    assert isinstance(
        second.address_policy,
        AddressPolicy,
    )

    assert first.address_policy is not second.address_policy
    assert first.smtp_server.address_policy is first.address_policy
    assert second.smtp_server.address_policy is second.address_policy

    assert not first.address_policy.custom_addresses_enabled
    assert not second.address_policy.custom_addresses_enabled
    first.address_policy.set_custom_addresses_enabled(True)

    assert first.address_policy.custom_addresses_enabled is True
    assert second.address_policy.custom_addresses_enabled is False


def test_application_builder_uses_persistent_backends(
    tmp_path,
    message,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path / "garlicsmtp"
    )

    first = ApplicationBuilder(
        paths=paths,
        settings=ApplicationSettings(),
        dek=dek,
    ).build()

    first.store.save(
        "bob@test.onion",
        message,
    )

    first.queue.backend.close()
    first.store.backend.close()

    second = ApplicationBuilder(
        paths=paths,
        settings=ApplicationSettings(),
        dek=dek,
    ).build()

    assert second.store.count(
        "bob@test.onion"
    ) == 1

    second.queue.backend.close()
    second.store.backend.close()



def test_application_builder_loads_settings(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path / "garlicsmtp"
    )

    paths.create_directories()

    paths.settings_file.write_text(
        """
hostname = "mail.example.onion"
local_domain = "example.onion"

[tor]
socks_host = "127.0.0.2"
socks_port = 9150
""".strip(),
        encoding="utf-8",
    )

    context = ApplicationBuilder(
        paths=paths,
        dek=dek,
    ).build()

    assert context.settings.hostname == (
        "mail.example.onion"
    )

    assert context.settings.local_domain == (
        "example.onion"
    )

    assert context.settings.tor.socks_port == 9150

    context.queue.backend.close()
    context.store.backend.close()


def test_application_builder_connects_runtime_services(
    tmp_path,
    dek,
    ):
    paths = ApplicationPaths(
        root_dir=tmp_path / "garlicsmtp"
    )

    context = ApplicationBuilder(
        paths=paths,
        settings=ApplicationSettings(),
        dek=dek,
    ).build()

    services = context.runtime.services

    assert len(services) == 6

    assert services[0] is context.smtp_server
    assert services[1] is context.imap_server
    assert isinstance(
        services[2],
        OnionPresenceHttpService,
    )
    assert services[3] is context.onion_service
    assert services[4] is context.queue_worker
    assert services[5] is context.tor_monitor

    assert context.runtime.tasks == [   
        context.smtp_server,
        context.imap_server,
        context.queue_worker,
        context.tor_monitor,
    ]

    assert (
        context.runtime.logger
        is context.logger
    )

    context.queue.backend.close()
    context.store.backend.close()

def test_application_builder_uses_development_paths():
    builder = ApplicationBuilder()

    assert (
        builder.paths.settings_file.name
        == "default.toml"
    )

    assert (
        builder.paths.settings_file
        .parent
        .name
        == "config"
    )

    assert (
        builder.paths.settings_file
        .exists()
    )


def test_application_builder_preserves_explicit_paths(
    tmp_path,
):
    paths = ApplicationPaths(
        root_dir=tmp_path / "garlicsmtp"
    )

    builder = ApplicationBuilder(
        paths=paths,
        settings=ApplicationSettings(),
    )

    assert builder.paths is paths

    assert builder.paths.settings_file == (
        tmp_path
        / "garlicsmtp"
        / "config"
        / "settings.toml"
    )

from garlicsmtp.application.builder import (
    ApplicationBuilder,
)


class FakeService:

    def __init__(
        self,
        name,
    ):
        self.name = name


def test_application_builder_puts_onion_service_after_smtp():
    smtp_server = FakeService(
        "smtp"
    )
    imap_server = FakeService(
        "imap"
    )
    queue_worker = FakeService(
        "queue"
    )
    onion_service = FakeService(
        "onion"
    )
    tor_monitor = FakeService(
        "tor_monitor"
    )

    runtime = ApplicationBuilder._build_runtime(
        smtp_server=smtp_server,
        imap_server=imap_server,
        queue_worker=queue_worker,
        onion_service=onion_service,
        tor_monitor=tor_monitor,
        onion_presence_http_service=None,
        logger=None,
    )

    assert runtime.services == [
        smtp_server,
        imap_server,
        onion_service,
        queue_worker,
        tor_monitor,
    ]


def test_application_builder_builds_onion_service(
    tmp_path,
):
    paths = ApplicationPaths.for_user(
        home=tmp_path
    )

    settings = ApplicationSettings()

    settings.tor.control_enabled = True

    builder = ApplicationBuilder(
        paths=paths,
        settings=settings,
    )

    onion_service = (
        builder._build_onion_service(
            settings
        )
    )

    assert isinstance(
        onion_service,
        OnionServiceManager,
    )

    assert (
        onion_service.identity_file
        == paths.onion_identity_file
    )

    assert onion_service.virtual_port == (
        settings.tor.onion_smtp_port
    )

    assert onion_service.target_host == (
        settings.smtp.host
    )

    assert onion_service.target_port == (
        settings.smtp.port
    )


def test_application_builder_delegates_onion_service_creation(
    tmp_path,
    monkeypatch,
):
    paths = ApplicationPaths.for_user(
        home=tmp_path,
    )

    settings = ApplicationSettings()

    expected_onion_service = object()
    calls = []

    def build_onion_service_manager(
        *,
        paths,
        settings,
        hostname_callback=None,
    ):
        calls.append(
            {
                "paths": paths,
                "settings": settings,
                "hostname_callback": hostname_callback,
            }
        )

        return expected_onion_service

    monkeypatch.setattr(
        builder_module,
        "build_onion_service_manager",
        build_onion_service_manager,
        raising=False,
    )

    builder = ApplicationBuilder(
        paths=paths,
        settings=settings,
    )

    hostname_callback = object()

    onion_service = builder._build_onion_service(
        settings,
        hostname_callback=hostname_callback,
    )

    assert onion_service is expected_onion_service

    assert calls == [
        {
            "paths": paths,
            "settings": settings,
            "hostname_callback": hostname_callback,
        }
    ]


def test_application_builder_disables_onion_service_when_tor_disabled(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path / "garlicsmtp"
    )

    settings = ApplicationSettings()

    settings.tor.enabled = False

    context = ApplicationBuilder(
        paths=paths,
        settings=settings,
        dek=dek,
    ).build()

    assert context.onion_service is None

    assert context.runtime.services == [
        context.smtp_server,
        context.imap_server,
        context.queue_worker,
        context.tor_monitor,
    ]


def test_application_builder_connects_onion_hostname_to_tor_status(
    tmp_path,
):
    paths = ApplicationPaths(
        root_dir=tmp_path / "garlicsmtp"
    )

    settings = ApplicationSettings()
    settings.tor.enabled = True

    builder = ApplicationBuilder(
        paths=paths,
        settings=settings,
    )

    onion_service = (
        builder._build_onion_service(
            settings
        )
    )

    onion_service.hostname = (
        ("a" * 56)
        + ".onion"
    )

    provider = (
        builder._build_tor_status_provider(
            settings,
            onion_service=onion_service,
        )
    )

    status = provider.initial_status()

    assert status.onion_hostname == (
        ("a" * 56)
        + ".onion"
    )


def test_application_builder_trusts_local_onion_sender_key(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path,
    )

    settings = ApplicationSettings()
    settings.tor.enabled = True

    context = ApplicationBuilder(
        paths=paths,
        settings=settings,
        dek=dek,
    ).build()

    onion_service = context.onion_service

    hostname = (
        ("a" * 56)
        + ".onion"
    )

    assert onion_service is not None
    assert (
        onion_service.hostname_callback
        is not None
    )

    onion_service.hostname_callback(
        hostname
    )
    assert context.address_policy is not None

    assert (
        context.address_policy.canonical_sender
        == "garlicsmtp@" + hostname
    )

    assert context.address_policy.allows_sender(
        "garlicsmtp@" + hostname
    )

    assert not context.address_policy.allows_sender(
        "personalizzato@" + hostname
    )

    public_key = (
        context.signer.private_key
        .public_key()
        .public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
    )

    assert (
        context.verifier
        .trust_store
        .is_trusted(
            "garlicsmtp@" + hostname,
            public_key,
        )
    )


def test_application_builder_wires_trust_aware_verifier_into_smtp_server(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path,
    )

    context = ApplicationBuilder(
        paths=paths,
        settings=ApplicationSettings(),
        dek=dek,
    ).build()

    verifier = context.smtp_server.verifier

    assert isinstance(
        verifier,
        Ed25519MessageVerifier,
    )

    assert isinstance(
        verifier.trust_store,
        FileTrustStore,
    )

    assert (
        verifier.trust_store.path
        == tmp_path / "trusted_keys.json"
    )


def test_application_builder_preserves_trusted_key_across_builds(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path,
    )

    first_context = ApplicationBuilder(
        paths=paths,
        settings=ApplicationSettings(),
        dek=dek,
    ).build()

    first_store = (
        first_context.smtp_server
        .verifier
        .trust_store
    )

    sender = "alice@sender.onion"
    public_key = b"a" * 32

    first_store.trust(
        sender,
        public_key,
    )

    second_context = ApplicationBuilder(
        paths=paths,
        settings=ApplicationSettings(),
        dek=dek,
    ).build()

    second_store = (
        second_context.smtp_server
        .verifier
        .trust_store
    )

    assert second_store.is_trusted(
        sender,
        public_key,
    )


def test_application_builder_configures_e2ee_capability(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path / "garlicsmtp"
    )

    settings = ApplicationSettings()
    settings.tor.enabled = False

    context = ApplicationBuilder(
        paths=paths,
        settings=settings,
        dek=dek,
    ).build()

    identity = EncryptionIdentity(
        paths.root_dir / "encryption.key",
        dek=dek,
    )

    capability = EncryptionCapability.parse(
        context.smtp_server.e2ee_capability
    )

    assert (
        capability.public_key.public_bytes_raw()
        == identity.private_key
        .public_key()
        .public_bytes_raw()
    )

    context.queue.backend.close()
    context.store.backend.close()


def test_application_builder_builds_persistent_encryption_key_store(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path,
    )

    context = ApplicationBuilder(
        paths=paths,
        settings=ApplicationSettings(),
        dek=dek,
    ).build()

    assert isinstance(
        context.encryption_key_store,
        FileEncryptionKeyStore,
    )

    assert (
        context.encryption_key_store.path
        == tmp_path / "encryption_keys.json"
    )

    context.queue.backend.close()


def test_application_builder_pins_discovered_e2ee_key(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path,
    )

    context = ApplicationBuilder(
        paths=paths,
        settings=ApplicationSettings(),
        dek=dek,
    ).build()

    onion_transport = (
        context.transport.default_transport
    )

    host = "a" * 56 + ".onion"

    capability = EncryptionCapability.parse(
        (
            "v=1; alg=x25519; "
            "key=CQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="
        )
    )

    assert (
        onion_transport.e2ee_capability_callback
        is not None
    )

    onion_transport.e2ee_capability_callback(
        host,
        capability,
    )

    assert (
        context.encryption_key_store.get(host)
        == b"\x09" + bytes(31)
    )

    context.queue.backend.close()


def test_application_builder_wires_remote_encryption_before_queue(
        tmp_path,
        message,
        dek,
    ):
        paths = ApplicationPaths(
            root_dir=tmp_path,
        )

        settings = ApplicationSettings()
        settings.tor.enabled = False

        context = ApplicationBuilder(
            paths=paths,
            settings=settings,
            dek=dek,
        ).build()

        host = "b" * 56 + ".onion"

        message.envelope.recipients = [
            f"bob@{host}"
        ]

        message.headers.add(
            "Subject",
            "Builder secret",
        )

        message.body = (
            "BUILDER-QUEUE-PLAINTEXT-SENTINEL"
        )

        recipient_private_key = (
            X25519PrivateKey.generate()
        )

        context.encryption_key_store.remember(
            host,
            recipient_private_key
            .public_key()
            .public_bytes_raw(),
        )

        try:
            result = context.pipeline.execute(
                PipelineContext(
                    message=message,
                )
            )

            assert result.accepted is True
            assert context.queue.size() == 1

            item = context.queue.dequeue()
            encrypted = item.message

            assert (
                encrypted.headers.get(
                    ENCRYPTION_HEADER
                )
                is not None
            )

            assert (
                "BUILDER-QUEUE-PLAINTEXT-SENTINEL"
                not in encrypted.body
            )

            decrypted = MessageDecryptor().decrypt(
                encrypted,
                recipient_private_key,
            )

            assert decrypted.body == (
                "BUILDER-QUEUE-PLAINTEXT-SENTINEL"
            )

            assert decrypted.headers.get(
                "Subject"
            ) == "Builder secret"

        finally:
            context.queue.backend.close()
            context.store.backend.close()


def test_application_queue_persists_remote_message_as_ciphertext(
    tmp_path,
    message,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path,
    )

    settings = ApplicationSettings()
    settings.tor.enabled = False

    context = ApplicationBuilder(
        paths=paths,
        settings=settings,
        dek=dek,
    ).build()

    host = "c" * 56 + ".onion"

    message.envelope.recipients = [
        f"bob@{host}"
    ]

    message.headers.add(
        "Subject",
        "SQLite secret",
    )

    sentinel = (
        "SQLITE-QUEUE-PLAINTEXT-SENTINEL"
    )

    message.body = sentinel

    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    context.encryption_key_store.remember(
        host,
        recipient_private_key
        .public_key()
        .public_bytes_raw(),
    )

    try:
        result = context.pipeline.execute(
            PipelineContext(
                message=message,
            )
        )

        assert result.accepted is True
        assert context.queue.size() == 1

        connection = connect_encrypted_sqlite(
            paths.queue_database,
            dek=dek,
        )

        try:
            row = connection.execute(
                """
                SELECT payload
                FROM queue_items
                """
            ).fetchone()
        finally:
            connection.close()

        assert row is not None

        payload = row[0]

        assert sentinel not in payload
        assert "SQLite secret" not in payload

        restored = context.queue.peek()

        assert restored is not None

        assert (
            restored.message.headers.get(
                ENCRYPTION_HEADER
            )
            is not None
        )

        decrypted = MessageDecryptor().decrypt(
            restored.message,
            recipient_private_key,
        )

        assert decrypted.body == sentinel

        assert decrypted.headers.get(
            "Subject"
        ) == "SQLite secret"

    finally:
        context.queue.backend.close()
        context.store.backend.close()


def test_application_builder_wires_first_contact_discovery_before_queue(
    tmp_path,
    message,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path,
    )

    settings = ApplicationSettings()
    settings.tor.enabled = False

    host = "d" * 56 + ".onion"

    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    class DiscoveryTransport:
        def __init__(self):
            self.discovered = []
            self.key_store = None

        def discover_e2ee_capability(
            self,
            hostname,
        ):
            self.discovered.append(
                hostname
            )

            self.key_store.remember(
                hostname,
                recipient_private_key
                .public_key()
                .public_bytes_raw(),
            )

        def deliver(self, item):
            raise AssertionError(
                "delivery must not happen "
                "during enqueue"
            )

    transport = DiscoveryTransport()

    context = ApplicationBuilder(
        paths=paths,
        settings=settings,
        default_transport=transport,
        dek=dek,
    ).build()

    transport.key_store = (
        context.encryption_key_store
    )

    message.envelope.recipients = [
        f"bob@{host}"
    ]

    sentinel = (
        "FIRST-CONTACT-BUILDER-SENTINEL"
    )

    message.body = sentinel

    try:
        result = context.pipeline.execute(
            PipelineContext(
                message=message,
            )
        )

        assert result.accepted is True

        assert transport.discovered == [
            host
        ]

        assert context.queue.size() == 1

        item = context.queue.peek()

        assert item is not None
        assert sentinel not in item.message.body

        decrypted = MessageDecryptor().decrypt(
            item.message,
            recipient_private_key,
        )

        assert decrypted.body == sentinel

    finally:
        context.queue.backend.close()
        context.store.backend.close()


def test_application_builder_first_contact_pins_discovered_onion_key(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path,
    )

    settings = ApplicationSettings()
    settings.tor.enabled = False

    host = "e" * 56 + ".onion"

    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    capability = EncryptionCapability(
        public_key=(
            recipient_private_key
            .public_key()
        )
    ).serialize()

    class FakeConnection:
        def __init__(self):
            self.socket = object()
            self.closed = False

        def close(self):
            self.closed = True

    class FakeSocksClient:
        def __init__(self):
            self.connection = (
                FakeConnection()
            )
            self.connected = []

        def connect(
            self,
            hostname,
            port,
        ):
            self.connected.append(
                (hostname, port)
            )

            return self.connection

    class FakeSMTPClient:
        def discover_e2ee_capability(
            self,
        ):
            return capability

        def deliver(
            self,
            message,
        ):
            raise AssertionError(
                "first-contact discovery "
                "must not deliver"
            )

    socks = FakeSocksClient()

    onion = OnionTransport(
        socks_client=socks,
        smtp_client_factory=(
            lambda connection:
            FakeSMTPClient()
        ),
    )

    context = ApplicationBuilder(
        paths=paths,
        settings=settings,
        default_transport=onion,
        dek=dek,
    ).build()

    try:
        assert (
            context.encryption_key_store.get(
                host
            )
            is None
        )

        onion.discover_e2ee_capability(
            host
        )

        assert (
            context.encryption_key_store.get(
                host
            )
            == recipient_private_key
            .public_key()
            .public_bytes_raw()
        )

        assert socks.connected == [
            (host, 25)
        ]

        assert (
            socks.connection.closed
            is True
        )

    finally:
        context.queue.backend.close()
        context.store.backend.close()


def test_application_builder_first_contact_persists_ciphertext(
    tmp_path,
    message,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path,
    )

    settings = ApplicationSettings()
    settings.tor.enabled = False

    host = "f" * 56 + ".onion"

    recipient_private_key = (
        X25519PrivateKey.generate()
    )

    capability = EncryptionCapability(
        public_key=(
            recipient_private_key
            .public_key()
        )
    ).serialize()

    class FakeConnection:
        def __init__(self):
            self.socket = object()
            self.closed = False

        def close(self):
            self.closed = True

    class FakeSocksClient:
        def __init__(self):
            self.connection = (
                FakeConnection()
            )
            self.connected = []

        def connect(
            self,
            hostname,
            port,
        ):
            self.connected.append(
                (hostname, port)
            )
            return self.connection

    class FakeSMTPClient:
        def discover_e2ee_capability(
            self,
        ):
            return capability

        def deliver(
            self,
            message,
        ):
            raise AssertionError(
                "message must only be queued "
                "during pipeline processing"
            )

    socks = FakeSocksClient()

    onion = OnionTransport(
        socks_client=socks,
        smtp_client_factory=(
            lambda connection:
            FakeSMTPClient()
        ),
    )

    context = ApplicationBuilder(
        paths=paths,
        settings=settings,
        default_transport=onion,
        dek=dek,
    ).build()

    try:
        message.envelope.recipients = [
            f"bob@{host}"
        ]

        message.headers.fields[
            "Subject"
        ] = "FIRST-CONTACT-SUBJECT"

        message.body = (
            "FIRST-CONTACT-PLAINTEXT-SENTINEL"
        )

        result = context.pipeline.execute(
            PipelineContext(
                message=message,
            )
        )

        assert result.accepted is True

        assert (
            context.encryption_key_store.get(
                host
            )
            == recipient_private_key
            .public_key()
            .public_bytes_raw()
        )

        assert socks.connected == [
            (host, 25)
        ]

        assert (
            socks.connection.closed
            is True
        )

        connection = connect_encrypted_sqlite(
            paths.queue_database,
            dek=dek,
        )

        try:
            row = connection.execute(
                """
                SELECT payload
                FROM queue_items
                """
            ).fetchone()
        finally:
            connection.close()

        assert row is not None

        payload = row[0]

        assert (
            "FIRST-CONTACT-PLAINTEXT-SENTINEL"
            not in payload
        )

        assert (
            "FIRST-CONTACT-SUBJECT"
            not in payload
        )

        item = context.queue.peek()

        assert item is not None

        assert (
            item.message.headers.get(
                ENCRYPTION_HEADER
            )
            is not None
        )

        decrypted = MessageDecryptor().decrypt(
            item.message,
            recipient_private_key,
        )

        assert decrypted.body == (
            "FIRST-CONTACT-PLAINTEXT-SENTINEL"
        )

        assert (
            decrypted.headers.get(
                "Subject"
            )
            == "FIRST-CONTACT-SUBJECT"
        )

    finally:
        context.queue.backend.close()
        context.store.backend.close()


def test_application_builder_wires_inbound_e2ee_decryption(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path,
    )

    settings = ApplicationSettings()
    settings.tor.enabled = False

    context = ApplicationBuilder(
        paths=paths,
        settings=settings,
        dek=dek,
    ).build()

    try:
        assert isinstance(
            context.smtp_server.decryptor,
            MessageDecryptor,
        )

        expected_identity = EncryptionIdentity(
            paths.root_dir / "encryption.key",
            dek=dek,
        )

        assert (
            context.smtp_server
            .encryption_private_key
            .private_bytes_raw()
            == expected_identity
            .private_key
            .private_bytes_raw()
        )

        capability = EncryptionCapability.parse(
            context.smtp_server.e2ee_capability
        )

        assert (
            capability.public_key
            .public_bytes_raw()
            == context.smtp_server
            .encryption_private_key
            .public_key()
            .public_bytes_raw()
        )

    finally:
        context.queue.backend.close()
        context.store.backend.close()


def test_application_builder_delivers_inbound_e2ee_plaintext_to_mailbox(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path,
    )

    settings = ApplicationSettings()
    settings.tor.enabled = True

    context = ApplicationBuilder(
        paths=paths,
        settings=settings,
        dek=dek,
    ).build()
    local_hostname = "a" * 56 + ".onion"

    assert context.onion_service is not None
    assert context.onion_service.hostname_callback is not None

    context.onion_service.hostname_callback(local_hostname)

    try:
        recipient = f"garlicsmtp@{local_hostname}"

        plaintext = MailMessage(
            envelope=Envelope(
                sender="alice@sender.onion",
                recipients=[
                    recipient,
                ],
            ),
            headers=MailHeaders(
                fields={
                    "Subject": (
                        "INBOUND-E2EE-SECRET-SUBJECT"
                    ),
                }
            ),
            body=(
                "INBOUND-E2EE-SECRET-BODY"
            ),
        )

        encrypted = MessageEncryptor().encrypt(
            plaintext,
            context.smtp_server
            .encryption_private_key
            .public_key(),
        )

        serialized = SMTPClient.serialize_message(
            encrypted
        )

        class DataSocket:
            def __init__(self):
                self.sent = b""

                data_lines = [
                    line.encode("utf-8")
                    + b"\r\n"
                    for line in serialized.split(
                        "\r\n"
                    )
                ]

                self.buffer = [
                    b"EHLO sender.onion\r\n",
                    (
                        b"MAIL FROM:"
                        b"<alice@sender.onion>\r\n"
                    ),
                    (
                        f"RCPT TO:<{recipient}>\r\n"
                        .encode("utf-8")
                    ),
                    b"DATA\r\n",
                    *data_lines,
                    b".\r\n",
                    b"QUIT\r\n",
                ]

            def settimeout(self, value):
                self.timeout = value

            def sendall(self, data: bytes):
                self.sent += data

            def recv(self, size):
                if self.buffer:
                    return self.buffer.pop(0)

                return b""

            def close(self):
                pass

        client = DataSocket()

        context.smtp_server.handle_connection(
            client,
            ("127.0.0.1", 10000),
        )

        ids = context.store.list_messages(
            recipient
        )

        assert len(ids) == 1

        stored = context.store.get(
            recipient,
            ids[0],
        )

        assert stored is not None

        assert (
            stored.headers.get(
                "Subject"
            )
            == "INBOUND-E2EE-SECRET-SUBJECT"
        )

        assert (
            stored.body
            == "INBOUND-E2EE-SECRET-BODY"
        )

        assert (
            stored.envelope.sender
            == "alice@sender.onion"
        )

        assert (
            stored.envelope.recipients
            == [
                recipient,
            ]
        )

        assert (
            b"250 Message accepted"
            in client.sent
        )

    finally:
        context.queue.backend.close()
        context.store.backend.close()


def test_application_builder_verifies_signed_inbound_e2ee_message(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path,
    )

    settings = ApplicationSettings()
    settings.tor.enabled = True

    context = ApplicationBuilder(
        paths=paths,
        settings=settings,
        dek=dek,
    ).build()
    local_hostname = "a" * 56 + ".onion"

    assert context.onion_service is not None
    assert context.onion_service.hostname_callback is not None

    context.onion_service.hostname_callback(local_hostname)

    try:
        sender = "alice@sender.onion"
        recipient = f"garlicsmtp@{local_hostname}"

        signing_private_key = (
            Ed25519PrivateKey.generate()
        )

        context.smtp_server.verifier.trust_store.trust(
            sender,
            signing_private_key
            .public_key()
            .public_bytes_raw(),
        )

        plaintext = MailMessage(
            envelope=Envelope(
                sender=sender,
                recipients=[
                    recipient,
                ],
            ),
            headers=MailHeaders(
                fields={
                    "Subject": (
                        "SIGNED-E2EE-SUBJECT"
                    ),
                }
            ),
            body="SIGNED-E2EE-BODY",
        )

        MessageSigner(
            signing_private_key
        ).sign(plaintext)

        encrypted = MessageEncryptor().encrypt(
            plaintext,
            context.smtp_server
            .encryption_private_key
            .public_key(),
        )

        serialized = SMTPClient.serialize_message(
            encrypted
        )

        class DataSocket:
            def __init__(self):
                self.sent = b""

                data_lines = [
                    line.encode("utf-8")
                    + b"\r\n"
                    for line in serialized.split(
                        "\r\n"
                    )
                ]

                self.buffer = [
                    b"EHLO sender.onion\r\n",
                    (
                        b"MAIL FROM:"
                        b"<alice@sender.onion>\r\n"
                    ),
                    (
                        f"RCPT TO:<{recipient}>\r\n"
                        .encode("utf-8")
                    ),
                    b"DATA\r\n",
                    *data_lines,
                    b".\r\n",
                    b"QUIT\r\n",
                ]

            def settimeout(self, value):
                self.timeout = value

            def sendall(self, data: bytes):
                self.sent += data

            def recv(self, size):
                if self.buffer:
                    return self.buffer.pop(0)

                return b""

            def close(self):
                pass

        client = DataSocket()

        context.smtp_server.handle_connection(
            client,
            ("127.0.0.1", 10000),
        )

        entries = context.store.list_entries(
            recipient
        )

        assert len(entries) == 1

        assert (
            entries[0].verification_status
            == VerificationStatus.VERIFIED
        )

        ids = context.store.list_messages(
            recipient
        )

        assert len(ids) == 1

        stored = context.store.get(
            recipient,
            ids[0],
        )

        assert stored is not None

        assert (
            stored.headers.get("Subject")
            == "SIGNED-E2EE-SUBJECT"
        )

        assert (
            stored.body
            == "SIGNED-E2EE-BODY"
        )

        assert (
            stored.envelope.sender
            == sender
        )

        assert (
            stored.envelope.recipients
            == [recipient]
        )

        assert (
            b"250 Message accepted"
            in client.sent
        )

    finally:
        context.queue.backend.close()
        context.store.backend.close()


def test_application_builder_preserves_plaintext_smtp_inbound_delivery(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path,
    )

    settings = ApplicationSettings()
    settings.tor.enabled = True

    context = ApplicationBuilder(
        paths=paths,
        settings=settings,
        dek=dek,
    ).build()
    local_hostname = "a" * 56 + ".onion"

    assert context.onion_service is not None
    assert context.onion_service.hostname_callback is not None

    context.onion_service.hostname_callback(local_hostname)

    try:
        sender = "alice@sender.onion"
        recipient = f"garlicsmtp@{local_hostname}"

        plaintext = MailMessage(
            envelope=Envelope(
                sender=sender,
                recipients=[
                    recipient,
                ],
            ),
            headers=MailHeaders(
                fields={
                    "Subject": (
                        "PLAINTEXT-INBOUND-SUBJECT"
                    ),
                }
            ),
            body="PLAINTEXT-INBOUND-BODY",
        )

        serialized = SMTPClient.serialize_message(
            plaintext
        )

        class DataSocket:
            def __init__(self):
                self.sent = b""

                data_lines = [
                    line.encode("utf-8")
                    + b"\r\n"
                    for line in serialized.split(
                        "\r\n"
                    )
                ]

                self.buffer = [
                    b"EHLO sender.onion\r\n",
                    (
                        f"MAIL FROM:<{sender}>\r\n"
                        .encode("utf-8")
                    ),
                    (
                        f"RCPT TO:<{recipient}>\r\n"
                        .encode("utf-8")
                    ),
                    b"DATA\r\n",
                    *data_lines,
                    b".\r\n",
                    b"QUIT\r\n",
                ]

            def settimeout(self, value):
                self.timeout = value

            def sendall(self, data: bytes):
                self.sent += data

            def recv(self, size):
                if self.buffer:
                    return self.buffer.pop(0)

                return b""

            def close(self):
                pass

        client = DataSocket()

        context.smtp_server.handle_connection(
            client,
            ("127.0.0.1", 10000),
        )

        ids = context.store.list_messages(
            recipient
        )

        assert len(ids) == 1

        stored = context.store.get(
            recipient,
            ids[0],
        )

        assert stored is not None

        assert (
            stored.headers.get("Subject")
            == "PLAINTEXT-INBOUND-SUBJECT"
        )

        assert (
            stored.body
            == "PLAINTEXT-INBOUND-BODY"
        )

        assert stored.envelope.sender == sender

        assert (
            stored.envelope.recipients
            == [recipient]
        )

        assert (
            b"250 Message accepted"
            in client.sent
        )

    finally:
        context.queue.backend.close()
        context.store.backend.close()


def test_application_builder_wires_imap_authenticator(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path,
    )

    settings = ApplicationSettings()
    settings.tor.enabled = False

    authenticator = MemoryAuthenticator(
        {
            "alice": "secret",
        }
    )

    context = ApplicationBuilder(
        paths=paths,
        settings=settings,
        imap_authenticator=authenticator,
        dek=dek,
    ).build()

    try:
        assert (
            context.imap_server.authenticator
            is authenticator
        )
    finally:
        context.queue.backend.close()
        context.store.backend.close()


def test_application_builder_uses_persistent_imap_authenticator_by_default(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path,
    )

    settings = ApplicationSettings()
    settings.tor.enabled = False

    context = ApplicationBuilder(
        paths=paths,
        settings=settings,
        dek=dek,
    ).build()

    try:
        assert isinstance(
            context.imap_server.authenticator,
            PersistentImapAuthenticator,
        )

        assert (
            context.imap_server.authenticator.path
            == paths.imap_credentials_file
        )
    finally:
        context.queue.backend.close()
        context.store.backend.close()


def test_application_builder_wires_attachment_policy_before_delivery(
    tmp_path,
    message,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path,
    )

    settings = ApplicationSettings()
    settings.tor.enabled = False

    context = ApplicationBuilder(
        paths=paths,
        settings=settings,
        dek=dek,
    ).build()

    message.envelope.recipients = [
        "bob@test.onion"
    ]

    pipeline_context = PipelineContext(
        message=message,
        attachments=[
            MimeAttachment(
                filename="document.pdf",
                declared_mime="application/pdf",
                content=b"MZ executable",
            ),
        ],
    )

    try:
        result = context.pipeline.execute(
            pipeline_context
        )

        assert result.accepted is False
        assert result.reject_reason == (
            "Attachment rejected"
        )

        assert context.store.list_messages(
            "bob@test.onion"
        ) == []

    finally:
        context.queue.backend.close()


def test_application_builder_uses_admin_attachment_limit(
    tmp_path,
    message,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path / "garlicsmtp"
    )

    paths.create_directories()

    admin_store = AttachmentLimitAdminStore(
        path=paths.attachment_limit_file
    )

    admin_store.create(
        password="secret-password"
    )

    admin_store.change_limit(
        password="secret-password",
        limit_bytes=500_000,
    )

    context = ApplicationBuilder(
        paths=paths,
        settings=ApplicationSettings(),
        dek=dek,
    ).build()

    try:
        result = context.pipeline.execute(
            PipelineContext(
                message=message,
                attachments=[
                    MimeAttachment(
                        filename="document.pdf",
                        declared_mime="application/pdf",
                        content=(
                            b"%PDF-"
                            + b"x" * 599_995
                        ),
                    ),
                ],
            )
        )

        assert result.accepted is False
        assert result.reject_reason == (
            "Attachment rejected"
        )

    finally:
        context.queue.backend.close()
        context.store.backend.close()

    context.queue.backend.close()
    context.store.backend.close()


def test_application_builder_uses_default_attachment_limit_when_admin_file_missing(
    tmp_path,
    message,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path / "garlicsmtp"
    )

    context = ApplicationBuilder(
        paths=paths,
        settings=ApplicationSettings(),
        dek=dek,
    ).build()

    try:
        result = context.pipeline.execute(
            PipelineContext(
                message=message,
                attachments=[
                    MimeAttachment(
                        filename="document.pdf",
                        declared_mime="application/pdf",
                        content=(
                            b"%PDF-"
                            + b"x" * 599_995
                        ),
                    ),
                ],
            )
        )

        assert result.accepted is True

    finally:
        context.queue.backend.close()
        context.store.backend.close()


def test_application_builder_rejects_invalid_admin_attachment_limit(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path / "garlicsmtp"
    )

    paths.create_directories()

    paths.attachment_limit_file.write_text(
        """
{
    "limit_bytes": 0,
    "password_hash": "unused"
}
""".strip(),
        encoding="utf-8",
    )

    with pytest.raises(
        ValueError,
        match=(
            "limit_bytes must be "
            "a positive integer"
        ),
    ):
        ApplicationBuilder(
            paths=paths,
            settings=ApplicationSettings(),
            dek=dek,
        ).build()


def test_application_builder_rejects_missing_dek(
    tmp_path,
):
    paths = ApplicationPaths(
        root_dir=tmp_path / "garlicsmtp"
    )

    with pytest.raises(
        ValueError,
        match="DEK",
    ):
        ApplicationBuilder(
            paths=paths,
            settings=ApplicationSettings(),
        ).build()

    assert not paths.mailbox_database.exists()
    assert not paths.queue_database.exists()


def test_application_builder_registers_http_presence_before_onion(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path / "garlicsmtp"
    )

    settings = ApplicationSettings()
    settings.tor.onion_http_target_port = 18080

    context = ApplicationBuilder(
        paths=paths,
        settings=settings,
        dek=dek,
    ).build()

    try:
        services = context.runtime.services

        http_services = [
            service
            for service in services
            if isinstance(
                service,
                OnionPresenceHttpService,
            )
        ]

        assert len(http_services) == 1

        http_service = http_services[0]

        assert context.onion_presence_http_service is http_service

        assert http_service.host == "127.0.0.1"
        assert http_service.port == 18080

        assert (
            services.index(http_service) + 1
            == services.index(context.onion_service)
        )
    finally:
        context.queue.backend.close()
        context.store.backend.close()


def test_application_builder_omits_http_presence_when_tor_disabled(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(
        root_dir=tmp_path / "garlicsmtp"
    )

    settings = ApplicationSettings()
    settings.tor.enabled = False

    context = ApplicationBuilder(
        paths=paths,
        settings=settings,
        dek=dek,
    ).build()

    try:
        assert context.onion_service is None
        assert context.onion_presence_http_service is None

        assert not any(
            isinstance(service, OnionPresenceHttpService)
            for service in context.runtime.services
        )
    finally:
        context.queue.backend.close()
        context.store.backend.close()


def test_application_builder_ignores_custom_page_file_when_disabled(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(root_dir=tmp_path / "garlicsmtp")
    settings = ApplicationSettings()
    settings.tor.onion_custom_page_enabled = False
    settings.tor.onion_custom_page_path = str(
        tmp_path / "missing.html"
    )

    context = ApplicationBuilder(
        paths=paths,
        settings=settings,
        dek=dek,
    ).build()

    try:
        http_service = next(
            service
            for service in context.runtime.services
            if isinstance(service, OnionPresenceHttpService)
        )

        assert http_service.custom_page_enabled is False
        assert http_service.custom_html is None
    finally:
        context.queue.backend.close()
        context.store.backend.close()


def test_application_builder_loads_enabled_custom_page(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(root_dir=tmp_path / "garlicsmtp")
    html_path = tmp_path / "personal.html"
    custom_html = (
        "<html><head><title>Pagina personale</title></head>"
        "<body><h1>Benvenuti</h1></body></html>"
    )
    html_path.write_text(custom_html, encoding="utf-8")

    settings = ApplicationSettings()
    settings.tor.onion_custom_page_enabled = True
    settings.tor.onion_custom_page_path = str(html_path)

    context = ApplicationBuilder(
        paths=paths,
        settings=settings,
        dek=dek,
    ).build()

    try:
        http_service = next(
            service
            for service in context.runtime.services
            if isinstance(service, OnionPresenceHttpService)
        )

        assert http_service.custom_page_enabled is True
        assert http_service.custom_html == custom_html
    finally:
        context.queue.backend.close()
        context.store.backend.close()



def test_application_builder_configures_enabled_onion_website(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(root_dir=tmp_path / "garlicsmtp")

    website_index = tmp_path / "website" / "index.html"
    website_index.parent.mkdir()
    website_index.write_text(
        "<html><body><h1>GarlicSMTP Website</h1></body></html>",
        encoding="utf-8",
    )

    settings = ApplicationSettings()
    settings.tor.onion_website_enabled = True
    settings.tor.onion_website_index_path = str(website_index)

    context = ApplicationBuilder(
        paths=paths,
        settings=settings,
        dek=dek,
    ).build()

    try:
        http_service = next(
            service
            for service in context.runtime.services
            if isinstance(service, OnionPresenceHttpService)
        )

        assert http_service.website_enabled is True
        assert http_service.website_index_path == str(website_index)
    finally:
        context.queue.backend.close()
        context.store.backend.close()



def test_application_builder_website_overrides_missing_custom_page(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(root_dir=tmp_path / "garlicsmtp")

    website_index = tmp_path / "website" / "index.html"
    website_index.parent.mkdir()
    website_index.write_text(
        "<html><body><h1>Website</h1></body></html>",
        encoding="utf-8",
    )

    settings = ApplicationSettings()
    settings.tor.onion_website_enabled = True
    settings.tor.onion_website_index_path = str(website_index)

    settings.tor.onion_custom_page_enabled = True
    settings.tor.onion_custom_page_path = str(
        tmp_path / "missing-custom.html"
    )

    context = ApplicationBuilder(
        paths=paths,
        settings=settings,
        dek=dek,
    ).build()

    try:
        http_service = next(
            service
            for service in context.runtime.services
            if isinstance(service, OnionPresenceHttpService)
        )

        assert http_service.website_enabled is True
        assert http_service.website_index_path == str(website_index)
        assert http_service.custom_html is None
    finally:
        context.queue.backend.close()
        context.store.backend.close()



def test_application_builder_rejects_missing_enabled_custom_page(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(root_dir=tmp_path / "garlicsmtp")

    settings = ApplicationSettings()
    settings.tor.onion_custom_page_enabled = True
    settings.tor.onion_custom_page_path = str(
        tmp_path / "missing.html"
    )

    with pytest.raises(FileNotFoundError):
        ApplicationBuilder(
            paths=paths,
            settings=settings,
            dek=dek,
        ).build()


def test_application_builder_rejects_oversized_custom_page(
    tmp_path,
    dek,
):
    paths = ApplicationPaths(root_dir=tmp_path / "garlicsmtp")
    html_path = tmp_path / "oversized.html"

    html_path.write_bytes(b"A" * (256 * 1024 + 1))

    settings = ApplicationSettings()
    settings.tor.onion_custom_page_enabled = True
    settings.tor.onion_custom_page_path = str(html_path)

    with pytest.raises(ValueError, match="256 KiB"):
        ApplicationBuilder(
            paths=paths,
            settings=settings,
            dek=dek,
        ).build()


def test_application_builder_does_not_read_oversized_custom_page(
    tmp_path,
    dek,
    monkeypatch,
):
    paths = ApplicationPaths(root_dir=tmp_path / "garlicsmtp")
    html_path = tmp_path / "oversized.html"
    html_path.write_bytes(b"A" * (256 * 1024 + 1))

    settings = ApplicationSettings()
    settings.tor.onion_custom_page_enabled = True
    settings.tor.onion_custom_page_path = str(html_path)

    original_read_text = Path.read_text

    def guarded_read_text(self, *args, **kwargs):
        if self == html_path:
            pytest.fail(
                "Oversized custom HTML must not use Path.read_text()"
            )
        return original_read_text(self, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", guarded_read_text)

    with pytest.raises(ValueError, match="256 KiB"):
        ApplicationBuilder(
            paths=paths,
            settings=settings,
            dek=dek,
        ).build()


@pytest.mark.parametrize(
    "failure",
    ["missing-file", "invalid-html"],
)
def test_application_builder_validates_custom_page_before_backends(
    tmp_path,
    dek,
    monkeypatch,
    failure,
):
    paths = ApplicationPaths(root_dir=tmp_path / "garlicsmtp")
    html_path = tmp_path / "personal.html"

    if failure == "invalid-html":
        html_path.write_text(
            "<html><body><script>alert(1)</script></body></html>",
            encoding="utf-8",
        )

    settings = ApplicationSettings()
    settings.tor.onion_custom_page_enabled = True
    settings.tor.onion_custom_page_path = str(html_path)

    def unexpected_backend_creation(*args, **kwargs):
        pytest.fail(
            "Backend creation must not precede custom page validation"
        )

    monkeypatch.setattr(
        ApplicationBuilder,
        "_build_store",
        unexpected_backend_creation,
    )
    monkeypatch.setattr(
        ApplicationBuilder,
        "_build_queue",
        unexpected_backend_creation,
    )

    expected_exception = (
        FileNotFoundError
        if failure == "missing-file"
        else ValueError
    )

    with pytest.raises(expected_exception):
        ApplicationBuilder(
            paths=paths,
            settings=settings,
            dek=dek,
        ).build()


@pytest.mark.parametrize(
    "failure",
    ["missing-path", "invalid-utf8", "oversized-html"],
)
def test_application_builder_rejects_invalid_custom_page_before_backends(
    tmp_path,
    dek,
    monkeypatch,
    failure,
):
    paths = ApplicationPaths(root_dir=tmp_path / "garlicsmtp")
    html_path = tmp_path / "personal.html"

    settings = ApplicationSettings()
    settings.tor.onion_custom_page_enabled = True

    if failure == "missing-path":
        settings.tor.onion_custom_page_path = None
    else:
        settings.tor.onion_custom_page_path = str(html_path)

        if failure == "invalid-utf8":
            html_path.write_bytes(b"\xff\xfe")
        else:
            html_path.write_bytes(b"A" * (256 * 1024 + 1))

    def unexpected_backend_creation(*args, **kwargs):
        pytest.fail(
            "Backend creation must not precede custom page validation"
        )

    monkeypatch.setattr(
        ApplicationBuilder,
        "_build_store",
        unexpected_backend_creation,
    )
    monkeypatch.setattr(
        ApplicationBuilder,
        "_build_queue",
        unexpected_backend_creation,
    )

    expected_exception = {
        "missing-path": ValueError,
        "invalid-utf8": UnicodeDecodeError,
        "oversized-html": ValueError,
    }[failure]

    with pytest.raises(expected_exception):
        ApplicationBuilder(
            paths=paths,
            settings=settings,
            dek=dek,
        ).build()


def test_application_builder_blocks_remote_rcpt_with_custom_addresses(
    tmp_path,
    dek,
):
    settings = ApplicationSettings()
    settings.tor.enabled = True

    context = ApplicationBuilder(
        paths=ApplicationPaths(root_dir=tmp_path),
        settings=settings,
        dek=dek,
    ).build()

    try:
        local_hostname = "a" * 56 + ".onion"
        remote_hostname = "b" * 56 + ".onion"

        assert context.onion_service is not None
        assert context.onion_service.hostname_callback is not None

        context.onion_service.hostname_callback(local_hostname)

        policy = context.address_policy
        assert policy is not None
        assert context.smtp_server.address_policy is policy

        policy.set_custom_addresses_enabled(True)

        session = SMTPSession(client_ip="127.0.0.1")

        dispatcher = context.smtp_server.address_policy
        assert dispatcher is policy

        from garlicsmtp.smtp.handlers.register import create_dispatcher

        smtp_dispatcher = create_dispatcher(
            address_policy=dispatcher,
        )

        smtp_dispatcher.dispatch(
            session,
            SMTPParser.parse("EHLO sender.onion"),
        )

        smtp_dispatcher.dispatch(
            session,
            SMTPParser.parse(
                f"MAIL FROM:<garlicsmtp@{remote_hostname}>"
            ),
        )

        local_recipient = f"personalizzato@{local_hostname}"
        remote_recipient = f"garlicsmtp@{remote_hostname}"

        accepted = smtp_dispatcher.dispatch(
            session,
            SMTPParser.parse(
                f"RCPT TO:<{local_recipient}>"
            ),
        )

        assert accepted.code == 250
        assert session.message.envelope.recipients == [
            local_recipient
        ]

        # Verifica il rifiuto del destinatario remoto
        # in una transazione SMTP indipendente.
        remote_session = SMTPSession(
            client_ip="127.0.0.1"
        )

        smtp_dispatcher.dispatch(
            remote_session,
            SMTPParser.parse("EHLO sender.onion"),
        )

        smtp_dispatcher.dispatch(
            remote_session,
            SMTPParser.parse(
                f"MAIL FROM:<garlicsmtp@{remote_hostname}>"
            ),
        )

        rejected = smtp_dispatcher.dispatch(
            remote_session,
            SMTPParser.parse(
                f"RCPT TO:<{remote_recipient}>"
            ),
        )

        assert rejected.code == 550
        assert (
            remote_session.message.envelope.recipients
            == []
        )

        assert session.message.envelope.recipients == [
            local_recipient
        ]

    finally:
        context.queue.backend.close()
        context.store.backend.close()


def test_application_builder_does_not_publish_onion_when_imap_start_fails():
    from garlicsmtp.core.engine import RuntimeState

    events = []

    class RecordingService:

        def __init__(self, name):
            self.name = name

        def start(self):
            events.append(("start", self.name))

            if self.name == "imap":
                raise OSError("IMAP binding failed")

        def stop(self):
            events.append(("stop", self.name))

    runtime = ApplicationBuilder._build_runtime(
        smtp_server=RecordingService("smtp"),
        imap_server=RecordingService("imap"),
        queue_worker=RecordingService("queue"),
        onion_service=RecordingService("onion"),
        tor_monitor=RecordingService("monitor"),
        onion_presence_http_service=RecordingService("http"),
        logger=None,
    )

    with pytest.raises(
        OSError,
        match="IMAP binding failed",
    ):
        runtime.start()

    assert runtime.state is RuntimeState.STOPPED

    assert events == [
        ("start", "smtp"),
        ("start", "imap"),
        ("stop", "smtp"),
    ]


def test_application_builder_preserves_encrypted_identities(
    tmp_path,
    dek,
):
    from garlicsmtp.security.signing_identity import (
        SigningIdentity,
    )

    paths = ApplicationPaths(
        root_dir=tmp_path / "garlicsmtp"
    )

    settings = ApplicationSettings()
    settings.tor.enabled = False

    encryption_path = (
        paths.root_dir / "encryption.key"
    )
    signing_path = (
        paths.root_dir / "signing.key"
    )

    first = ApplicationBuilder(
        paths=paths,
        settings=settings,
        dek=dek,
    ).build()

    try:
        assert encryption_path.is_file()
        assert signing_path.is_file()

        original_encryption_data = (
            encryption_path.read_bytes()
        )
        original_signing_data = (
            signing_path.read_bytes()
        )

        original_encryption_key = (
            first.smtp_server
            .encryption_private_key
            .public_key()
            .public_bytes_raw()
        )

        original_signing_key = (
            SigningIdentity(
                signing_path,
                dek=dek,
            )
            .private_key
            .public_key()
            .public_bytes_raw()
        )

        assert len(original_encryption_data) == 61
        assert len(original_signing_data) == 61

    finally:
        first.queue.backend.close()
        first.store.backend.close()

    second = ApplicationBuilder(
        paths=paths,
        settings=settings,
        dek=dek,
    ).build()

    try:
        assert encryption_path.is_file()
        assert signing_path.is_file()

        assert (
            encryption_path.read_bytes()
            == original_encryption_data
        )

        assert (
            signing_path.read_bytes()
            == original_signing_data
        )

        assert (
            second.smtp_server
            .encryption_private_key
            .public_key()
            .public_bytes_raw()
            == original_encryption_key
        )

        assert (
            SigningIdentity(
                signing_path,
                dek=dek,
            )
            .private_key
            .public_key()
            .public_bytes_raw()
            == original_signing_key
        )

        capability = EncryptionCapability.parse(
            second.smtp_server.e2ee_capability
        )

        assert (
            capability.public_key.public_bytes_raw()
            == original_encryption_key
        )

    finally:
        second.queue.backend.close()
        second.store.backend.close()


def test_application_builder_preserves_identities_after_account_recovery(
    tmp_path,
):
    from garlicsmtp.security.auth.account_credentials import (
        AccountCredentialStore,
    )
    from garlicsmtp.security.at_rest_key_manager import (
        AtRestKeyManager,
    )
    from garlicsmtp.security.signing_identity import (
        SigningIdentity,
    )

    paths = ApplicationPaths(
        root_dir=tmp_path / "garlicsmtp"
    )

    settings = ApplicationSettings()
    settings.tor.enabled = False

    credentials_path = (
        paths.root_dir / "account-credentials.json"
    )

    credentials = AccountCredentialStore(
        path=credentials_path,
    )

    username = "alice"
    old_password = "Garlic1!"
    new_password = "NewGarlic2!"

    manager = AtRestKeyManager()

    old_recovery = manager.generate_recovery_key()
    new_recovery = manager.generate_recovery_key()

    credentials.create(
        username=username,
        password=old_password,
    )

    credentials.enable_recovery(
        username=username,
        password=old_password,
        recovery_key=old_recovery,
    )

    original_dek = credentials.unlock_dek_with_password(
        username=username,
        password=old_password,
    )

    encryption_path = (
        paths.root_dir / "encryption.key"
    )
    signing_path = (
        paths.root_dir / "signing.key"
    )

    first = ApplicationBuilder(
        paths=paths,
        settings=settings,
        dek=original_dek,
    ).build()

    try:
        original_encryption_data = (
            encryption_path.read_bytes()
        )
        original_signing_data = (
            signing_path.read_bytes()
        )

        original_encryption_key = (
            first.smtp_server
            .encryption_private_key
            .public_key()
            .public_bytes_raw()
        )

        original_signing_key = (
            SigningIdentity(
                signing_path,
                dek=original_dek,
            )
            .private_key
            .public_key()
            .public_bytes_raw()
        )

        assert len(original_encryption_data) == 61
        assert len(original_signing_data) == 61

    finally:
        first.queue.backend.close()
        first.store.backend.close()

    credentials.reset_password_with_recovery(
        username=username,
        recovery_key=old_recovery,
        new_password=new_password,
        new_recovery_key=new_recovery,
    )

    reopened = AccountCredentialStore(
        path=credentials_path,
    )

    recovered_dek = reopened.unlock_dek_with_password(
        username=username,
        password=new_password,
    )

    assert recovered_dek == original_dek

    assert (
        reopened.unlock_dek_with_recovery(
            username=username,
            recovery_key=new_recovery,
        )
        == original_dek
    )

    assert not reopened.authenticate(
        username=username,
        password=old_password,
    )

    with pytest.raises(ValueError):
        reopened.unlock_dek_with_password(
            username=username,
            password=old_password,
        )

    with pytest.raises(ValueError):
        reopened.unlock_dek_with_recovery(
            username=username,
            recovery_key=old_recovery,
        )

    assert (
        encryption_path.read_bytes()
        == original_encryption_data
    )
    assert (
        signing_path.read_bytes()
        == original_signing_data
    )

    second = ApplicationBuilder(
        paths=paths,
        settings=settings,
        dek=recovered_dek,
    ).build()

    try:
        assert (
            second.smtp_server
            .encryption_private_key
            .public_key()
            .public_bytes_raw()
            == original_encryption_key
        )

        assert (
            SigningIdentity(
                signing_path,
                dek=recovered_dek,
            )
            .private_key
            .public_key()
            .public_bytes_raw()
            == original_signing_key
        )

        capability = EncryptionCapability.parse(
            second.smtp_server.e2ee_capability
        )

        assert (
            capability.public_key.public_bytes_raw()
            == original_encryption_key
        )

        assert (
            encryption_path.read_bytes()
            == original_encryption_data
        )

        assert (
            signing_path.read_bytes()
            == original_signing_data
        )

    finally:
        second.queue.backend.close()
        second.store.backend.close()