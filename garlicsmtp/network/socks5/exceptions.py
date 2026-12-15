# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

class Socks5Error(Exception):
    pass


class Socks5ConnectionError(Socks5Error):
    pass


class Socks5HandshakeError(Socks5Error):
    pass