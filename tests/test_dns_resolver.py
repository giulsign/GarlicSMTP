# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.transport.dns.records import MXRecord


def test_mx_record():
    record = MXRecord(
        priority=10,
        exchange="mail.example.com",
    )

    assert record.priority == 10
    assert record.exchange == "mail.example.com"