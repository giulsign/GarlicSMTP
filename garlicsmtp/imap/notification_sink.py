# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from typing import Protocol


class IMAPNotificationSink(Protocol):
    def notify_mailbox_changed(
        self,
        exists: int,
    ) -> None: ...

    def notify_expunge(
        self,
        sequence: int,
    ) -> None: ...

    def has_notifications(
        self,
    ) -> bool: ...


    def drain_notifications(
        self,
    ) -> tuple[str, ...]: ...