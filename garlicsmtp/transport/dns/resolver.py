# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import dns.resolver

from garlicsmtp.transport.dns.exceptions import DNSLookupError
from garlicsmtp.transport.dns.records import MXRecord


class DNSResolver:

    def lookup_mx(self, domain: str) -> list[MXRecord]:
        try:
            answers = dns.resolver.resolve(
                domain,
                "MX",
            )

            records = [
                MXRecord(
                    priority=answer.preference,
                    exchange=str(answer.exchange).rstrip("."),
                )
                for answer in answers
            ]

            return sorted(
                records,
                key=lambda record: record.priority,
            )

        except Exception as exc:
            raise DNSLookupError(
                f"MX lookup failed for {domain}: {exc}"
            ) from exc