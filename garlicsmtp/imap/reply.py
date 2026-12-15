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
class IMAPReply(IMAPResponse):

    text: str

    def serialize(self) -> str:
        return self.text + "\r\n"

    def send(
        self,
        connection: TextConnection,
    ) -> None:
        connection.send(
            self.serialize()
        )

    @classmethod
    def untagged(
        cls,
        status: str,
        message: str,
    ) -> "IMAPReply":
        return cls(
            f"* {status} {message}"
        )

    @classmethod
    def tagged(
        cls,
        tag: str,
        status: str,
        message: str,
    ) -> "IMAPReply":
        return cls(
            f"{tag} {status} {message}"
        )