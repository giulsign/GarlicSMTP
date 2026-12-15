# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.core.pipeline import PipelineContext
from garlicsmtp.queue.manager import QueueManager
from garlicsmtp.queue.stage import QueueStage


def test_queue_stage(message):

    queue = QueueManager()

    stage = QueueStage(queue)

    context = PipelineContext(message)

    stage.process(context)

    assert queue.size() == 1

    item = queue.dequeue()

    assert item.message is message