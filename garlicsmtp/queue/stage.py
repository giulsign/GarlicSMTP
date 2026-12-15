# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from garlicsmtp.core.pipeline.stage import PipelineStage

from garlicsmtp.queue.factory import QueueFactory
from garlicsmtp.queue.manager import QueueManager


class QueueStage(PipelineStage):

    def __init__(self, queue: QueueManager):

        self.queue = queue

    def process(self, context):

        item = QueueFactory.create(
            context.message
        )

        self.queue.enqueue(item)