# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.queue.factory import QueueFactory


def test_queue_factory(message):

    item = QueueFactory.create(message)

    assert item.message is message

    assert item.attempts == 0

    assert item.next_retry is None

    assert item.id

    assert item.created is not None