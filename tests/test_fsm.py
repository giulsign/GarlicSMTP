# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.smtp.session import SMTPSession
from garlicsmtp.smtp.parser import SMTPParser
from garlicsmtp.smtp.fsm import SMTPStateMachine


session = SMTPSession("127.0.0.1")

cmd = SMTPParser.parse(
    "MAIL FROM:<a@test.onion>"
)

try:

    SMTPStateMachine.validate(
        session,
        cmd
    )

    
except Exception as e:

    print(type(e).__name__)

    print(e)
