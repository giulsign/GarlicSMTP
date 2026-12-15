# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from dataclasses import dataclass
from datetime import datetime
from uuid import uuid4


@dataclass(slots=True)
class BaseEvent:

    event_id: str
    created: datetime

    @classmethod
    def create(cls):

        return cls(

            event_id=str(uuid4()),

            created=datetime.now()

        )
