# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from abc import ABC, abstractmethod


class QueueBackend(ABC):

    @abstractmethod
    def enqueue(self, item):
        pass

    @abstractmethod
    def peek(self):
        pass

    @abstractmethod
    def ack(self, item):
        pass

    @abstractmethod
    def nack(self, item):
        pass

    @abstractmethod
    #
    # Legacy API.
    # New code should use peek() + ack().
    #
    def dequeue(self):
        pass

    @abstractmethod
    def size(self):
        pass

    @abstractmethod
    def empty(self):
        pass

    @abstractmethod
    def update(self, item):
        """Persist changes made to an existing QueueItem."""
        pass

    @abstractmethod
    def retry_pending(self):
        """Make suspended queue items immediately eligible for retry."""
        pass