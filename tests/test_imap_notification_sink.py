# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.imap.null_notification_sink import (
    NullIMAPNotificationSink,
)


def test_null_notification_sink_discards_notifications():
    sink = NullIMAPNotificationSink()

    sink.notify_mailbox_changed(5)
    sink.notify_expunge(2)

    assert sink.has_notifications() is False
    assert sink.drain_notifications() == ()