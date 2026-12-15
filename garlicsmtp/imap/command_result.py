# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from dataclasses import dataclass
from enum import Enum

from garlicsmtp.imap.response import IMAPResponse


class IMAPCommandAction(Enum):
    COMPLETE = "complete"
    ENTER_IDLE = "enter_idle"


@dataclass(frozen=True)
class IMAPCommandResult:
    responses: tuple[IMAPResponse, ...]
    action: IMAPCommandAction = (
        IMAPCommandAction.COMPLETE
    )

    @classmethod
    def complete(
        cls,
        responses: list[IMAPResponse],
    ) -> "IMAPCommandResult":
        return cls(
            responses=tuple(responses),
            action=IMAPCommandAction.COMPLETE,
        )

    @classmethod
    def enter_idle(
        cls,
        responses: list[IMAPResponse],
    ) -> "IMAPCommandResult":
        return cls(
            responses=tuple(responses),
            action=IMAPCommandAction.ENTER_IDLE,
        )

    def as_list(
        self,
    ) -> list[IMAPResponse]:
        return list(self.responses)