# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import uuid4

from garlicsmtp.core.events.base import BaseEvent
from garlicsmtp.models import MailMessage


@dataclass(slots=True)
class MailAcceptedEvent(BaseEvent):
    message: MailMessage

    @classmethod
    def from_message(cls, message: MailMessage):
        return cls(
            event_id=str(uuid4()),
            created=datetime.now(UTC),
            message=message,
        )