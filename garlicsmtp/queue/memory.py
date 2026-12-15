# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from collections import deque

from garlicsmtp.queue.backend import QueueBackend


class MemoryQueueBackend(QueueBackend):

    def __init__(self):

        self.queue = deque()

    def enqueue(self, item):

        self.queue.append(item)

    def dequeue(self):
        #
        # Legacy API.
        # New code should use peek() + ack().
        #

        if not self.queue:

            return None

        return self.queue.popleft()

    def size(self):

        return len(self.queue)
    
    def empty(self):
        return not self.queue


    def peek(self):
        for item in self.queue:
            if item.ready():
                return item

        return None
    
    def ack(self, item):
        try:
            self.queue.remove(
                item
            )
        except ValueError:
            return False

        return True
    
    def nack(self, item):
        return True
    

    def update(self, item):
        return True

    def retry_pending(self):
        retried = 0

        for item in self.queue:
            if item.next_retry is None:
                continue

            item.next_retry = None
            retried += 1

        return retried
