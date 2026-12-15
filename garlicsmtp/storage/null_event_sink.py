# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.storage.event_sink import (
    StoreEventSink,
)


class NullStoreEventSink(StoreEventSink):

    def message_added(
        self,
        mailbox: str,
    ) -> None:
        pass

    def message_removed(
        self,
        mailbox: str,
        sequence_number: int,
    ) -> None:
        pass

    def flags_changed(
        self,
        mailbox: str,
    ) -> None:
        pass
