# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.smtp.handlers.base import SMTPHandler

from garlicsmtp.smtp.replies import ReplyFactory

from garlicsmtp.smtp.state import SMTPState


class MailHandler(SMTPHandler):

    def handle(self, session, command):

        session.message.envelope.sender = command.arguments["from"]

        session.state = SMTPState.WAIT_RCPT

        return ReplyFactory.ok(
            "Sender OK"
        )
