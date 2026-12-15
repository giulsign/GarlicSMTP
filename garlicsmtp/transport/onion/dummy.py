# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.queue.item import QueueItem
from garlicsmtp.transport.base import Transport


class DummyOnionTransport(Transport):

    def __init__(self):
        self.delivered = []

    def deliver(self, item: QueueItem) -> bool:
        self.delivered.append(item)
        return True