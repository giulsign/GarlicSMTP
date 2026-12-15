# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from __future__ import annotations
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from garlicsmtp.core.engine.runtime import (
        Runtime,
    )

from garlicsmtp.application.address_policy import (
    AddressPolicy,
)
from garlicsmtp.application.context import (
    ApplicationContext,
)
from garlicsmtp.configuration import (
    ApplicationPaths,
    ApplicationSettings,
    ConfigurationLoader,
)
from garlicsmtp.core.pipeline import (
    LoggerStage,
    Pipeline,
)
from garlicsmtp.queue.manager import (
    QueueManager,
)
from garlicsmtp.queue.sqlite import (
    SQLiteQueueBackend,
)
from garlicsmtp.queue.stage import (
    QueueStage,
)
from garlicsmtp.storage.delivery_stage import (
    DeliveryStage,
)
from garlicsmtp.storage.sqlite import (
    SQLiteMessageStoreBackend,
)
from garlicsmtp.storage.store import (
    MessageStore,
)
from garlicsmtp.transport.manager import (
    TransportManager,
)
from garlicsmtp.transport.onion.transport import (
    OnionTransport,
)
from garlicsmtp.imap.server import (
    IMAPServer,
)
from garlicsmtp.logger import (
    Logger,
)
from garlicsmtp.queue.worker import (
    QueueWorker,
)
from garlicsmtp.smtp.server import (
    SMTPServer,
)
from garlicsmtp.logger import Logger
from garlicsmtp.storage.backend import (
    MessageStoreBackend,
)
from garlicsmtp.transport.base import Transport
from garlicsmtp.application.tor_monitor_service import (
    TorMonitorService,
)
from garlicsmtp.application.tor_status_provider import (
    TorStatusProvider,
)
from garlicsmtp.application.event_hub import (
    ApplicationEventHub,
)
from garlicsmtp.application.event_log import (
    ApplicationEventLog,
)
from garlicsmtp.application.event_service import (
    ApplicationEventService,
)
from garlicsmtp.tor.control import (
    SafeCookieAuthenticator,
    TorControlClient,
    TorControlConnection,
)
from garlicsmtp.tor.onion_service_manager import (
    OnionServiceManager,    
)
from garlicsmtp.security.signer import (
    MessageSigner,
)
from garlicsmtp.security.signing_identity import (
    SigningIdentity,
)
from garlicsmtp.security.trust_store import (
    FileTrustStore,
)
from garlicsmtp.security.verifier import (
    Ed25519MessageVerifier,
)
from garlicsmtp.security.encryption_identity import (
    EncryptionIdentity,
)
from garlicsmtp.security.encryption_capability import (
    EncryptionCapability,
)
from garlicsmtp.security.encryption_key_store import (
    FileEncryptionKeyStore,
)
from garlicsmtp.security.encryptor import (
    MessageEncryptor,
)
from garlicsmtp.security.decryptor import (
    MessageDecryptor,
)
from garlicsmtp.security.auth import Authenticator
from garlicsmtp.security.auth.persistent_imap_authenticator import (
    PersistentImapAuthenticator,
)
from garlicsmtp.tor.onion_service_factory import (
    build_onion_service_manager,
)
from garlicsmtp.application.attachment_policy_stage import (
    AttachmentPolicyStage,
)
from garlicsmtp.storage.attachment_store import (
    AttachmentStore,
)
from garlicsmtp.application.attachment_limit_admin import (
    AttachmentLimitAdminStore,
)
from garlicsmtp.application.onion_presence_http_service import (
    OnionPresenceHttpService,
)


class ApplicationBuilder:

    def __init__(
        self,
        *,
        paths: ApplicationPaths | None = None,
        settings: ApplicationSettings | None = None,
        configuration_loader: ConfigurationLoader | None = None,
        default_transport: Transport | None = None,
        queue_backend=None,
        message_store_backend: MessageStoreBackend | None = None,
        logger: Logger | None = None,
        imap_authenticator: Authenticator | None = None,
        dek: bytes | None = None,
    ) -> None:
        self.dek = dek
        self.paths = (
            paths
            if paths is not None
            else ApplicationPaths.for_development()
        )

        self.configuration_loader = (
            configuration_loader
            or ConfigurationLoader()
        )

        self.settings = settings
        self.default_transport = default_transport
        self.queue_backend = queue_backend
        self.message_store_backend = (
            message_store_backend
        )
        self.logger = logger
        self.imap_authenticator = imap_authenticator

    def build(
        self,
    ) -> ApplicationContext:
        if not isinstance(self.dek, bytes) or len(self.dek) != 32:
            raise ValueError("DEK non valida o mancante")

        self.paths.create_directories()

        attachment_limit = None

        if self.paths.attachment_limit_file.exists():
            attachment_limit = (
                AttachmentLimitAdminStore(
                    path=self.paths.attachment_limit_file
                ).get_limit()
            )

        settings = (
            self.settings
            or self.configuration_loader.load(
                self.paths.settings_file
            )
        )

        onion_presence_http_service = None
        
        if settings.tor.enabled:
            website_enabled = settings.tor.onion_website_enabled
            custom_page_enabled = (
                settings.tor.onion_custom_page_enabled
                and not website_enabled
            )
            custom_html = None

            if custom_page_enabled:

                custom_page_path = settings.tor.onion_custom_page_path

                if not custom_page_path:
                    raise ValueError(
                        "Custom Onion page is enabled but no HTML path is configured"
                    )

                with Path(custom_page_path).open("rb") as html_file:
                    html_bytes = html_file.read(256 * 1024 + 1)

                if len(html_bytes) > 256 * 1024:
                    raise ValueError(
                        "Custom Onion HTML exceeds the maximum size of 256 KiB"
                    )

                custom_html = html_bytes.decode("utf-8")

            onion_presence_http_service = OnionPresenceHttpService(
                host="127.0.0.1",
                port=settings.tor.onion_http_target_port,
                custom_html=custom_html,
                custom_page_enabled=custom_page_enabled,
                website_enabled=settings.tor.onion_website_enabled,
                website_index_path=settings.tor.onion_website_index_path,
            )

        local_domains = {
            settings.local_domain,
            settings.hostname,
        }

        logger = self._build_logger()
        event_hub = self._build_event_hub()

        event_log = self._build_event_log()

        event_service = self._build_event_service(
            event_log=event_log,
            event_hub=event_hub,
        )

        store = self._build_store()
        queue = self._build_queue()

        encryption_key_store = FileEncryptionKeyStore(
            self.paths.root_dir / "encryption_keys.json"
        )

        transport = self._build_transport(
            settings,
            encryption_key_store=encryption_key_store,
        )

        pipeline = self._build_pipeline(
            settings=settings,
            store=store,
            queue=queue,
            local_domains=local_domains,
            encryption_key_store=(
                encryption_key_store
            ),
            transport=transport,
            attachment_limit=attachment_limit,
        )

        signing_identity = SigningIdentity(
            self.paths.root_dir / "signing.key",
            dek=self.dek,
        )

        encryption_identity = EncryptionIdentity(
            self.paths.root_dir / "encryption.key",
            dek=self.dek,
        )

        e2ee_capability = EncryptionCapability(
            public_key=(
                encryption_identity.private_key
                .public_key()
            )
        ).serialize()

        signer = MessageSigner(
            signing_identity.private_key
        )

        trust_store = FileTrustStore(
            self.paths.root_dir / "trusted_keys.json"
        )

        verifier = Ed25519MessageVerifier(
            trust_store=trust_store
        )

        signing_public_key = (
            signing_identity.private_key
            .public_key()
            .public_bytes_raw()
        )

        address_policy = AddressPolicy()

        def register_local_hostname(
            hostname: str,
        ) -> None:
            local_domains.add(
                hostname
            )
            address_policy.set_local_hostname(hostname)

            trust_store.trust(
                "garlicsmtp@" + hostname,
                signing_public_key,
            )

        smtp_server = self._build_smtp_server(
            settings=settings,
            pipeline=pipeline,
            logger=logger,
            verifier=verifier,
            e2ee_capability=e2ee_capability,
            encryption_private_key=(
                encryption_identity.private_key
            ),
            address_policy=address_policy,
        )

        imap_authenticator = (
            self.imap_authenticator
            or PersistentImapAuthenticator(
                path=self.paths.imap_credentials_file,
            )
        )

        imap_server = self._build_imap_server(
            settings=settings,
            store=store,
            authenticator=imap_authenticator,
        )

        queue_worker = self._build_queue_worker(
            queue=queue,
            transport=transport,
            logger=logger,
        )

        onion_service = None

        if settings.tor.enabled:
            onion_service = self._build_onion_service(
                settings,
                hostname_callback=register_local_hostname,
            )

        tor_status_provider = (
            self._build_tor_status_provider(
                settings,
                onion_service=onion_service,
            )
        )

        tor_monitor = self._build_tor_monitor(
            provider=tor_status_provider,
            event_hub=event_hub,
            event_service=event_service,
        )

        runtime = self._build_runtime(
            smtp_server=smtp_server,
            imap_server=imap_server,
            queue_worker=queue_worker,
            onion_service=onion_service,
            onion_presence_http_service=onion_presence_http_service,
            tor_monitor=tor_monitor,
            logger=logger,
        )
        return ApplicationContext(
            paths=self.paths,
            settings=settings,
            logger=logger,
            event_hub=event_hub,
            event_log=event_log,
            event_service=event_service,
            store=store,
            queue=queue,
            transport=transport,
            pipeline=pipeline,
            signer=signer,
            encryption_key_store=encryption_key_store,
            verifier=verifier,
            smtp_server=smtp_server,
            imap_server=imap_server,
            queue_worker=queue_worker,
            onion_service=onion_service,
            tor_monitor=tor_monitor,
            runtime=runtime,
            address_policy=address_policy,
            onion_presence_http_service=onion_presence_http_service,
        )

    def _build_store(
        self,
    ) -> MessageStore:
        backend = (
            self.message_store_backend
            or SQLiteMessageStoreBackend(
                self.paths.mailbox_database,
                dek=self.dek,
            )
        )   

        return MessageStore(
            backend=backend,
            attachment_store=AttachmentStore(
                self.paths.attachments_dir,
                dek=self.dek,
            ),
        )
    
    def _build_queue(
        self,
    ) -> QueueManager:
        backend = (
            self.queue_backend
            or SQLiteQueueBackend(
                self.paths.queue_database,
                dek=self.dek,
            )
        )

        return QueueManager(
            backend=backend
        )

    def _build_transport(
        self,
        settings: ApplicationSettings,
        *,
        encryption_key_store: FileEncryptionKeyStore,
    ) -> TransportManager:

        def remember_e2ee_capability(
            hostname,
            capability,
        ) -> None:
            encryption_key_store.remember(
                hostname,
                capability.public_key.public_bytes_raw(),
            )

        if self.default_transport is not None:
            default_transport = (
                self.default_transport
            )

            if isinstance(
                default_transport,
                OnionTransport,
            ):
                default_transport.e2ee_capability_callback = (
                    remember_e2ee_capability
                )

        else:
            default_transport = OnionTransport(
                socks_host=(
                    settings.tor.socks_host
                ),
                socks_port=(
                    settings.tor.socks_port
                ),
                e2ee_capability_callback=(
                    remember_e2ee_capability
                ),
            )

        return TransportManager(
            default_transport=default_transport
        )

    @staticmethod
    def _build_pipeline(
        *,
        settings: ApplicationSettings,
        store: MessageStore,
        queue: QueueManager,
        local_domains: set[str],
        encryption_key_store,
        transport: TransportManager,
        attachment_limit: int | None = None,
    ) -> Pipeline:
        queue_stage = QueueStage(
            queue
        )

        pipeline = Pipeline()

        pipeline.add(
            LoggerStage()
        )

        if attachment_limit is None:
            attachment_policy_stage = (
                AttachmentPolicyStage()
            )
        else:
            attachment_policy_stage = (
                AttachmentPolicyStage(
                    limit_bytes=attachment_limit
                )
            )

        pipeline.add(
            attachment_policy_stage
        )

        default_transport = (
            transport.default_transport
        )

        discover_encryption_key = getattr(
            default_transport,
            "discover_e2ee_capability",
            None,
)

        pipeline.add(
            DeliveryStage(
                store=store,
                queue_stage=queue_stage,
                local_domains=local_domains,
                encryptor=MessageEncryptor(),
                encryption_key_store=(
                    encryption_key_store
                ),
                discover_encryption_key=(
                    discover_encryption_key
                ),
            )
        )

        return pipeline

    def _build_logger(
        self,
    ) -> Logger:
        return self.logger or Logger()

    @staticmethod
    def _build_smtp_server(
        *,
        settings: ApplicationSettings,
        pipeline: Pipeline,
        logger: Logger,
        verifier: Ed25519MessageVerifier,
        e2ee_capability: str,
        encryption_private_key,
        address_policy: AddressPolicy,
    ) -> SMTPServer:
        return SMTPServer(
            pipeline=pipeline,
            host=settings.smtp.host,
            port=settings.smtp.port,
            hostname=settings.hostname,
            logger=logger,
            verifier=verifier,
            e2ee_capability=e2ee_capability,
            decryptor=MessageDecryptor(),
            encryption_private_key=(
                encryption_private_key
            ),
            address_policy=address_policy,
        )

    @staticmethod
    def _build_imap_server(
        *,
        settings: ApplicationSettings,
        store: MessageStore,
        authenticator: Authenticator | None = None,
    ) -> IMAPServer:
        return IMAPServer(
            host=settings.imap.host,
            port=settings.imap.port,
            hostname=settings.hostname,
            authenticator=authenticator,
            store=store,
        )

    @staticmethod
    def _build_queue_worker(
        *,
        queue: QueueManager,
        transport: TransportManager,
        logger: Logger,
    ) -> QueueWorker:
        return QueueWorker(
            queue=queue,
            transport=transport,
            logger=logger,
        )

    @staticmethod
    def _build_runtime(
        *,
        smtp_server: SMTPServer,
        imap_server: IMAPServer,
        queue_worker: QueueWorker,
        onion_service,
        tor_monitor: TorMonitorService,
        logger: Logger,
        onion_presence_http_service: OnionPresenceHttpService | None,
    ) -> Runtime:
        from garlicsmtp.core.engine.runtime import (
            Runtime,
        )

        services = [
            smtp_server,
            imap_server,
        ]

        if onion_presence_http_service is not None:
            services.append(onion_presence_http_service)

        if onion_service is not None:
            services.append(onion_service)

        services.extend([
            queue_worker,
            tor_monitor,
        ])

        return Runtime(
            services=services,
            tasks=[
                smtp_server,
                imap_server,
                queue_worker,
                tor_monitor,
            ],
            logger=logger,
        )

    def _build_onion_service(
        self,
        settings: ApplicationSettings,
        *,
        hostname_callback=None,
    ) -> OnionServiceManager:
        return build_onion_service_manager(
            paths=self.paths,
            settings=settings,
            hostname_callback=hostname_callback,
        )


    @staticmethod
    def _build_tor_status_provider(
        settings: ApplicationSettings,
        *,
        onion_service=None,
    ) -> TorStatusProvider:
        return TorStatusProvider(
            settings.tor,
            onion_hostname_provider=(
                (
                    lambda: onion_service.hostname
                )
                if onion_service is not None
                else None
            ),
        )


    @staticmethod
    def _build_tor_monitor(
        *,
        provider: TorStatusProvider,
        event_hub: ApplicationEventHub,
        event_service: ApplicationEventService,
    ) -> TorMonitorService:
        return TorMonitorService(
            provider=provider,
            event_hub=event_hub,
            event_service=event_service,
            interval_seconds=10.0,
        )

    @staticmethod
    def _build_event_hub(
    ) -> ApplicationEventHub:
        return ApplicationEventHub()

    @staticmethod
    def _build_event_log(
    ) -> ApplicationEventLog:
        return ApplicationEventLog(
            capacity=500
        )


    @staticmethod
    def _build_event_service(
        *,
        event_log: ApplicationEventLog,
        event_hub: ApplicationEventHub,
    ) -> ApplicationEventService:
        return ApplicationEventService(
            event_log=event_log,
            event_hub=event_hub,
        )
