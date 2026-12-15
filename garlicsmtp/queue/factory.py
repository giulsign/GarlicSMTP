# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from datetime import datetime, UTC
from uuid import uuid4

from garlicsmtp.models import MailMessage

from .item import QueueItem


class QueueFactory:
    @staticmethod
    def create(message: MailMessage) -> QueueItem:
        return QueueItem(
            id=str(uuid4()),
            created=datetime.now(UTC),
            attempts=0,
            next_retry=None,
            message=message,
        )