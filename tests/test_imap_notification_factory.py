# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.imap.idle import (
    IMAPIdleSession,
)
from garlicsmtp.imap.notification_factory import (
    notification_sink,
)
from garlicsmtp.imap.null_notification_sink import (
    NullIMAPNotificationSink,
)


def test_notification_sink_returns_idle_session():
    idle = IMAPIdleSession()

    assert notification_sink(idle) is idle


def test_notification_sink_returns_null_sink():
    sink = notification_sink(None)

    assert isinstance(
        sink,
        NullIMAPNotificationSink,
    )