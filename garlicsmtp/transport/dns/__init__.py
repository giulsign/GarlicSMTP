# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.transport.dns.records import MXRecord
from garlicsmtp.transport.dns.resolver import DNSResolver
from garlicsmtp.transport.dns.exceptions import DNSLookupError

__all__ = [
    "DNSResolver",
    "MXRecord",
    "DNSLookupError",
]