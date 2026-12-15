# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from dataclasses import dataclass


@dataclass(slots=True)
class GarlicSMTPConfig:
    hostname: str = "garlicsmtp.local"
    listen_host: str = "127.0.0.1"
    listen_port: int = 2525
    socks_host: str = "127.0.0.1"
    socks_port: int = 9050
    queue_directory: str = "./queue"
    mailbox_db: str = "mailboxes.db"