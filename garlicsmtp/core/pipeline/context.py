# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from dataclasses import dataclass, field

from garlicsmtp.models import MailMessage 
from garlicsmtp.storage.entry import (  
    VerificationStatus,
)

@dataclass
class PipelineContext:
    message: MailMessage
    accepted: bool = True
    reject_reason: str = ""
    transport: str = "onion"
    verification_status: VerificationStatus = (
        VerificationStatus.UNSIGNED
    )
    attachments: list = field(
        default_factory=list
    )
