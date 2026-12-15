# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.imap import IMAPReply


def test_imap_untagged_reply():

    reply = IMAPReply.untagged(
        "OK",
        "GarlicSMTP IMAP ready",
    )

    assert reply.serialize() == (
        "* OK GarlicSMTP IMAP ready\r\n"
    )


def test_imap_tagged_reply():

    reply = IMAPReply.tagged(
        "A001",
        "OK",
        "CAPABILITY completed",
    )

    assert reply.serialize() == (
        "A001 OK CAPABILITY completed\r\n"
    )