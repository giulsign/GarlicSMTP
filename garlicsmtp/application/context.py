# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from garlicsmtp.configuration import (
    ApplicationPaths,
    ApplicationSettings,
)
from garlicsmtp.core.pipeline import Pipeline
from garlicsmtp.imap.server import IMAPServer
from garlicsmtp.logger import Logger
from garlicsmtp.queue.manager import QueueManager
from garlicsmtp.queue.worker import QueueWorker
from garlicsmtp.smtp.server import SMTPServer
from garlicsmtp.storage.store import MessageStore
from garlicsmtp.transport.manager import (
    TransportManager,
)
from garlicsmtp.application.address_policy import (
    AddressPolicy,
)

if TYPE_CHECKING:
    from garlicsmtp.core.engine.runtime import (
        Runtime,
    )
    from garlicsmtp.application.onion_presence_http_service import (
        OnionPresenceHttpService,
    )

from garlicsmtp.application.tor_monitor_service import (
    TorMonitorService,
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
from garlicsmtp.tor.onion_service_manager import (
    OnionServiceManager,
)
from garlicsmtp.security.signer import (
    MessageSigner,
)
from garlicsmtp.security.verifier import (
    Ed25519MessageVerifier,
)
from garlicsmtp.security.encryption_key_store import (
    FileEncryptionKeyStore,
)


@dataclass(slots=True)
class ApplicationContext:

    paths: ApplicationPaths
    settings: ApplicationSettings

    logger: Logger
    event_hub: ApplicationEventHub

    event_log: ApplicationEventLog
    event_service: ApplicationEventService

    store: MessageStore
    queue: QueueManager
    transport: TransportManager
    pipeline: Pipeline
    signer: MessageSigner
    encryption_key_store: FileEncryptionKeyStore

    smtp_server: SMTPServer
    imap_server: IMAPServer
    queue_worker: QueueWorker

    runtime: Runtime
    tor_monitor: TorMonitorService
    onion_service: OnionServiceManager | None
    verifier: Ed25519MessageVerifier | None = None
    address_policy: AddressPolicy | None = None
    onion_presence_http_service: OnionPresenceHttpService | None = None

    