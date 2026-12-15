# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.security.signature_header import (
    SIGNATURE_HEADER,
)

class HeaderParser:
    @staticmethod
    def parse(lines):
        headers = {}
        current = None

        signature_name = SIGNATURE_HEADER.lower()
        signature_seen = False

        for line in lines:
            #
            # Header continuato (RFC5322 Folding)
            #
            if line.startswith((" ", "\t")):
                if current is not None:
                    headers[current] += (
                        " " + line.strip()
                    )

                continue

            if ":" not in line:
                continue

            key, value = line.split(":", 1)

            key = key.strip()
            value = value.strip()

            if key.lower() == signature_name:
                if signature_seen:
                    raise ValueError(
                        "Duplicate signature header"
                    )

                signature_seen = True

            headers[key] = value
            current = key

        return headers