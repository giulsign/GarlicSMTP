# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.network.socks5.request import (
    Socks5ConnectRequest,
)


def test_connect_request():

    req = Socks5ConnectRequest(
        host="example.onion",
        port=25,
    )

    data = req.serialize()

    assert data.startswith(
        b"\x05\x01\x00\x03"
    )

    assert data.endswith(
        b"\x00\x19"
    )  # porta 25