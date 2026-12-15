# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.smtp.session import SMTPSession
from garlicsmtp.smtp.state import SMTPState


def test_session_initial_state():
    session = SMTPSession("127.0.0.1")
    assert session.client_ip == "127.0.0.1"
    assert session.state == SMTPState.CONNECT