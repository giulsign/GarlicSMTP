# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

class ComposeViewModel:

    def __init__(
        self,
        composer,
    ) -> None:
        self.composer = composer

        self.sender = ""
        self.recipient = ""
        self.subject = ""
        self.body = ""
        self.attachments = []

    def send(
        self,
    ) -> bool:
        result = self.composer.send(
            sender=self.sender,
            recipient=self.recipient,
            subject=self.subject,
            body=self.body,
            attachments=self.attachments,
        )

        if result:
            self.clear()

        return result

    def clear(
        self,
    ) -> None:
        self.sender = ""
        self.recipient = ""
        self.subject = ""
        self.body = ""
        self.attachments = []

    def set_default_sender(
        self,
        hostname: str,
    ) -> None:
        if self.sender:
            return

        hostname = hostname.strip()

        if not hostname:
            return

        self.sender = (
            "garlicsmtp@"
            + hostname
        )
