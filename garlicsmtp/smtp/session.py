# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from dataclasses import dataclass, field

from garlicsmtp.models import Envelope, MailHeaders, MailMessage
from garlicsmtp.smtp.datareceiver import SMTPDataReceiver
from garlicsmtp.smtp.state import SMTPState


@dataclass(slots=True)
class SMTPSession:
    client_ip: str
    helo: str = ""
    authenticated: bool = False
    state: SMTPState = SMTPState.CONNECT
    data_error: str = ""
    receiver: SMTPDataReceiver = field(default_factory=SMTPDataReceiver)
    message: MailMessage = field(
        default_factory=lambda: MailMessage(
            envelope=Envelope(),
            headers=MailHeaders(),
        )
    )

    def reset_transaction(self):
        self.receiver = SMTPDataReceiver()
        self.message = MailMessage(
            envelope=Envelope(),
            headers=MailHeaders(),
        )
        self.data_error = ""
        self.state = SMTPState.WAIT_MAIL
