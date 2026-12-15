# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.smtp.rfc5322 import RFC5322Parser


def test_rfc5322_split():
    message = "Subject: Test\n\nHello\nWorld\n"

    headers, body = RFC5322Parser.split(message)

    assert headers == ["Subject: Test"]
    assert body == ["Hello", "World"]