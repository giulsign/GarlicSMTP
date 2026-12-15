# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from dataclasses import dataclass
from datetime import UTC, datetime

from garlicsmtp.models import MailMessage


@dataclass(slots=True)
class QueueItem:

    id: str

    created: datetime

    attempts: int = 0

    next_retry: datetime | None = None

    last_error: str | None = None

    message: MailMessage | None = None

    @classmethod
    def create(
        cls,
        item_id: str,
        message: MailMessage,
    ):
        return cls(
            id=item_id,
            created=datetime.now(UTC),
            message=message,
        )
    
    def ready(self) -> bool:

        if self.next_retry is None:
            return True

        return datetime.now(UTC) >= self.next_retry