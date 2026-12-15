# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.queue.factory import QueueFactory
from garlicsmtp.queue.manager import QueueManager
from garlicsmtp.queue.sqlite import SQLiteQueueBackend


def test_queue_survives_restart(tmp_path, message, dek):

    db = tmp_path / "queue.db"

    #
    # Prima istanza
    #

    queue = QueueManager(
        backend=SQLiteQueueBackend(db, dek=dek),
    )

    item = QueueFactory.create(message)

    queue.enqueue(item)

    assert queue.size() == 1

    #
    # Simula riavvio
    #

    queue = QueueManager(
        backend=SQLiteQueueBackend(db, dek=dek),
    )

    assert queue.size() == 1

    restored = queue.peek()

    assert restored is not None
    assert restored.id == item.id