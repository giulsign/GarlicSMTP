# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.smtp.handlers.base import SMTPHandler
from garlicsmtp.smtp.replies import ReplyFactory
from garlicsmtp.smtp.state import SMTPState


class EHLOHandler(SMTPHandler):

    def __init__(
        self,
        e2ee_capability: str | None = None,
    ):
        self.e2ee_capability = e2ee_capability

    def handle(self, session, command):
        session.helo = command.arguments["domain"]
        session.state = SMTPState.WAIT_MAIL

        message = f"Hello {session.helo}"

        if self.e2ee_capability is not None:
            message += (
                "\nGARLICSMTP-E2EE "
                + self.e2ee_capability
            )

        return ReplyFactory.ok(
            message
        )
