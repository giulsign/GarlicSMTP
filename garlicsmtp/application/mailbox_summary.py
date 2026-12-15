# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from dataclasses import dataclass


@dataclass(
    frozen=True,
    slots=True,
)
class MailboxSummary:

    address: str
    message_count: int

    def __post_init__(
        self,
    ) -> None:
        if not self.address:
            raise ValueError(
                "mailbox address cannot be empty"
            )

        if self.message_count < 0:
            raise ValueError(
                "message_count cannot be negative"
            )
