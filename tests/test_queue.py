# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.


from datetime import datetime

from garlicsmtp.queue.manager import QueueManager
from garlicsmtp.queue.item import QueueItem

from garlicsmtp.models import Envelope
from garlicsmtp.models import MailHeaders
from garlicsmtp.models import MailMessage


message = MailMessage(

    envelope=Envelope(
        sender="alice@test.onion",
        recipients=["bob@test.onion"]
    ),

    headers=MailHeaders(),
)

item = QueueItem(

    id="MSG000001",

    created=datetime.now(),

    attempts=0,

    next_retry=None,

    message=message

)

queue = QueueManager()

queue.enqueue(item)

assert queue.size() == 1

retrieved = queue.dequeue()

assert retrieved.id == "MSG000001"

assert queue.size() == 0

