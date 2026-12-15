# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

"""
SMTP Finite State Machine.
"""

from garlicsmtp.smtp.state import SMTPState
from garlicsmtp.exceptions import SMTPProtocolError


class SMTPStateMachine:
    """
    Validates SMTP command sequences.
    """

    _allowed = {

        SMTPState.CONNECT: {
            "EHLO",
            "HELO",
            "QUIT",
        },

        SMTPState.WAIT_MAIL: {
            "MAIL",
            "RSET",
            "NOOP",
            "QUIT",
        },

        SMTPState.WAIT_RCPT: {
            "RCPT",
            "RSET",
            "NOOP",
            "QUIT",
        },

        SMTPState.WAIT_DATA: {
            "RCPT",
            "DATA",
            "RSET",
            "NOOP",
            "QUIT",
        },

        SMTPState.RECEIVE_DATA: set(),

    }

    @classmethod
    def validate(cls, session, command):

        allowed = cls._allowed.get(
            session.state,
            set()
        )

        if command.command not in allowed:

            raise SMTPProtocolError(
                f"Command {command.command} not allowed "
                f"in state {session.state.name}"
            )
