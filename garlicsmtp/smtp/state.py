# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

"""
SMTP Session States.
"""

from enum import Enum, auto


class SMTPState(Enum):

    CONNECT = auto()

    GREETING = auto()

    WAIT_EHLO = auto()

    WAIT_MAIL = auto()

    WAIT_RCPT = auto()

    WAIT_DATA = auto()

    RECEIVE_DATA = auto()

    QUEUED = auto()

    DELIVERY = auto()

    QUIT = auto()

    CLOSED = auto()
