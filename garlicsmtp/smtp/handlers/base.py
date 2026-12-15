# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

"""
Base SMTP handler.
"""

from abc import ABC
from abc import abstractmethod


class SMTPHandler(ABC):

    @abstractmethod
    def handle(self, session, command):
        pass
