# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.queue.factory import QueueFactory
from garlicsmtp.transport.dummy import DummyTransport
from garlicsmtp.transport.manager import TransportManager


def test_transport_manager_delivers(message):

    item = QueueFactory.create(message)

    dummy = DummyTransport()
    manager = TransportManager(dummy)

    result = manager.deliver(item)

    assert result is True
    assert dummy.delivered == [item]