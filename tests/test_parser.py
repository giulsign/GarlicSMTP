# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.smtp.parser import SMTPParser


def test_parser_commands():
    assert SMTPParser.parse("EHLO onion").command == "EHLO"
    assert SMTPParser.parse("MAIL FROM:<alice@test.onion>").arguments["from"] == "alice@test.onion"
    assert SMTPParser.parse("RCPT TO:<bob@test.onion>").arguments["to"] == "bob@test.onion"
    assert SMTPParser.parse("DATA").command == "DATA"
    assert SMTPParser.parse("QUIT").command == "QUIT"