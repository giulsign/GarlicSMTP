# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.smtp.dispatcher import CommandDispatcher

from garlicsmtp.smtp.handlers.ehlo import EHLOHandler

from garlicsmtp.smtp.parser import SMTPParser

from garlicsmtp.smtp.session import SMTPSession


dispatcher = CommandDispatcher()

dispatcher.register(
    "EHLO",
    EHLOHandler()
)

session = SMTPSession(
    "127.0.0.1"
)

cmd = SMTPParser.parse(
    "EHLO garlic.onion"
)

reply = dispatcher.dispatch(
    session,
    cmd
)


