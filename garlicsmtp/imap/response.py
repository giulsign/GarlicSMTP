# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from abc import ABC, abstractmethod

from garlicsmtp.network.text import TextConnection


class IMAPResponse(ABC):

    @abstractmethod
    def send(
        self,
        connection: TextConnection,
    ) -> None:
        raise NotImplementedError