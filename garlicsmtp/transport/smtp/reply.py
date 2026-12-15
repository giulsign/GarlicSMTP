# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from dataclasses import dataclass


@dataclass(slots=True)
class SMTPServerReply:

    code: int

    message: str

    def capability(
        self,
        name: str,
    ) -> str | None:
        prefix = name + " "

        for line in self.message.splitlines():
            if line.startswith(prefix):
                return line[len(prefix):]

        return None