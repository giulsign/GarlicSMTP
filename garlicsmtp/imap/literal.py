# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from dataclasses import dataclass

from garlicsmtp.imap.response import (
    IMAPResponse,
)
from garlicsmtp.network.text import (
    TextConnection,
)


@dataclass(slots=True)
class IMAPLiteralResponse(IMAPResponse):

    prefix: str

    content: bytes

    suffix: str = ")"

    def send(
        self,
        connection: TextConnection,
    ) -> None:
        connection.send(
            f"{self.prefix} "
            f"{{{len(self.content)}}}\r\n"
        )

        connection.send_bytes(
            self.content
        )

        connection.send(
            f"\r\n{self.suffix}\r\n"
        )