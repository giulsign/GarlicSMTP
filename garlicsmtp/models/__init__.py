# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from .message import MailMessage
from .envelope import Envelope
from .header import MailHeaders
from .smtp import SMTPCommand, SMTPReply
from .onion import OnionAddress

__all__ = [
    "MailMessage",
    "Envelope",
    "MailHeaders",
    "SMTPCommand",
    "SMTPReply",
    "OnionAddress",
]
