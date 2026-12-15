# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.smtp.headerparser import HeaderParser
import pytest

from garlicsmtp.security.signature_header import (
    SIGNATURE_HEADER,
)


def test_header_parser():
    headers = HeaderParser.parse([
        "Subject: GarlicSMTP",
        "From: alice@test.onion",
        "To: bob@test.onion",
    ])

    assert headers["Subject"] == "GarlicSMTP"
    assert headers["From"] == "alice@test.onion"
    assert headers["To"] == "bob@test.onion"

    

def test_header_parser_rejects_duplicate_signature_case_insensitively():
    with pytest.raises(ValueError):
        HeaderParser.parse([
            f"{SIGNATURE_HEADER}: first",
            f"{SIGNATURE_HEADER.lower()}: second",
        ])