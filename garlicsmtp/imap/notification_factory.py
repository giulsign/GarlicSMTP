# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.imap.notification_sink import (
    IMAPNotificationSink,
)
from garlicsmtp.imap.null_notification_sink import (
    NullIMAPNotificationSink,
)


def notification_sink(
    idle: IMAPNotificationSink | None,
) -> IMAPNotificationSink:
    if idle is None:
        return NullIMAPNotificationSink()

    return idle