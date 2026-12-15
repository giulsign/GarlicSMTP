# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

class EventRegistry:

    def __init__(self):

        self.events = {}

    def register(self, event):

        self.events[event.__name__] = event

    def get(self, name):

        return self.events[name]
