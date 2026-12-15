# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.core.events.bus import EventBus
from garlicsmtp.core.events.handler import EventHandler
from garlicsmtp.core.events.mailaccepted import MailAcceptedEvent
from garlicsmtp.models import Envelope, MailHeaders, MailMessage

class PrintHandler(EventHandler):

    def handle(self, event):

        print("Ricevuta mail")


bus = EventBus()

bus.subscribe(

    MailAcceptedEvent,

    PrintHandler()

)



message = MailMessage(
    envelope=Envelope(
        sender="alice@test.onion",
        recipients=["bob@test.onion"],
    ),
    headers=MailHeaders(),
)

event = MailAcceptedEvent.from_message(message)

bus.publish(event)
