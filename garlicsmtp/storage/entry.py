# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from dataclasses import dataclass, field
from datetime import UTC, datetime

from garlicsmtp.models import MailMessage
from enum import Enum

class VerificationStatus(str, Enum):
    UNSIGNED = "unsigned"
    VERIFIED = "verified"
    INVALID = "invalid"
    UNKNOWN_KEY = "unknown_key"

@dataclass(slots=True)
class MessageEntry:

    id: str

    mailbox: str

    uid: int

    message: MailMessage

    internal_date: datetime = field(
        default_factory=lambda: datetime.now(UTC)
    )

    flags: set[str] = field(
        default_factory=set
    )

    verification_status: VerificationStatus = (
        VerificationStatus.UNSIGNED
    )